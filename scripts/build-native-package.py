#!/usr/bin/env python3
"""Stage a relocatable developer-preview app from the accepted laptop components.

Build output stays outside Git. This uses ad-hoc signing, not Developer ID or
notarization. Xcode/CLT is still required to compile generated simulations.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shlex
import shutil
import subprocess
from modelica_profiles import OPENIPSL_PINS, validate_libraries
from package_access import normalize, require_access

MAGIC = {bytes.fromhex(x) for x in ("cffaedfe", "feedfacf", "cafebabe", "bebafeca", "cafebabf", "bfbafeca")}


def images(root):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            with p.open("rb") as f:
                if f.read(4) in MAGIC:
                    yield p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True, help="Fresh staging/output directory")
    parser.add_argument("--libraries", type=Path, required=True)
    parser.add_argument("--openipsl-version", choices=OPENIPSL_PINS, default="3.2.0-dev")
    parser.add_argument("--cocoa-manifest", type=Path, required=True,
                        help="PASS manifest from build-cocoa-plugin.py with both accepted repairs")
    parser.add_argument("--developer-dir", type=Path, default=Path("/Applications/Xcode.app/Contents/Developer"))
    parser.add_argument("--profile-name", default="OpenModelica-1.27.2-preview",
                        help="Separate GUI settings/work directory name below ALSETLab")
    parser.add_argument("--bundle-identifier", default="org.alsetlab.openmodelica.preview")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", args.profile_name):
        parser.error("--profile-name must be a simple directory name")
    if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", args.bundle_identifier):
        parser.error("--bundle-identifier must be a reverse-DNS identifier")
    base, root, libraries = args.base.resolve(), args.root.resolve(), args.libraries.resolve()
    pins = validate_libraries(libraries, args.openipsl_version)
    cocoa = json.loads(args.cocoa_manifest.read_text())
    cocoa_plugin = Path(cocoa['plugin']).resolve()
    if cocoa.get('status') != 'PASS' or hashlib.sha256(cocoa_plugin.read_bytes()).hexdigest() != cocoa['plugin_sha256']:
        parser.error('Cocoa build manifest/payload does not verify')
    for name in ['qtbase', 'molten-vk', 'vulkan-headers']:
        if (Path('/opt/homebrew/opt')/name).resolve().name != cocoa['installed_build_dependencies'][name]:
            parser.error('Cocoa private ABI/build dependencies changed: '+name)
    for name in ['qt-6.12.0-accessibility-destroy-event.patch']:
        if hashlib.sha256((Path(__file__).resolve().parents[1]/'patches'/name).read_bytes()).hexdigest() != cocoa['inputs'][name]:
            parser.error('Cocoa patch provenance differs: '+name)
    if root.is_relative_to(base/'install-gui-v1.27.2-apple-04') or root.is_relative_to(base/'fmi-repair-rebuild-01') or root.is_relative_to(base/'cs-repair-20261101-01') or root.is_relative_to(libraries) or root.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Use a fresh output directory outside the inputs/repository')
    root.mkdir(parents=True, exist_ok=False)
    shutil.copy2(Path(__file__), root/"executed-builder.py.txt")
    project = Path(__file__).resolve().parents[1]
    accepted = base/"install-gui-v1.27.2-apple-04"
    repaired = base/"fmi-repair-rebuild-01/install-test"
    cs = base/"cs-repair-20261101-01/install-modelica-fmi/FMI"
    app = root/"OpenModelica 1.27.2 Preview.app"
    prefix = app/"Contents/Resources/omc"
    report = {"status": "RUNNING", "app": str(app), "library_metadata": pins, "commands": [],
              "profile_name": args.profile_name, "bundle_identifier": args.bundle_identifier,
              "scope": "Developer preview; ad-hoc signing only; Xcode/CLT required; GUI, relocation and numerical acceptance are separate"}
    env = dict(os.environ, DEVELOPER_DIR=str(args.developer_dir.resolve()),
               HOMEBREW_NO_AUTO_UPDATE="1", HOMEBREW_NO_ANALYTICS="1")

    def run(command, name):
        command = list(map(str, command))
        with (root/(name+".log")).open("a") as f:
            p = subprocess.run(command, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=600)
        report["commands"].append({"argv": command, "exit": p.returncode})
        if p.returncode:
            raise RuntimeError(f"{name} failed; see {root/(name+'.log')}")

    try:
        protected = [accepted/"bin/omc", accepted/"Applications/OMEdit-QtFix.app/Contents/MacOS/OMEdit",
                     accepted/"Applications/OMEdit-QtFix.app/Contents/PlugIns/platforms/libqcocoa.dylib",
                     cs/"Resources/Library/darwin64/libModelicaFMI.dylib"]
        report["protected_before"] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
        shutil.copytree(accepted/"Applications/OMEdit-QtFix.app", app, symlinks=True)
        shutil.copytree(accepted, prefix, symlinks=True, ignore=shutil.ignore_patterns("Applications", "__pycache__", "*.pyc", ".DS_Store"))
        # Integrate only the already accepted isolated ME runtime/loader repairs into the copy.
        for name in ["libOMSimulator.dylib", "libOpenModelicaFMIRuntimeC.a", "libfmilib.a", "OMSimulator/capi.py"]:
            shutil.copy2(repaired/"lib/omc"/name, prefix/"lib/omc"/name)
        payload = app/"Contents/Resources/libraries"
        payload.mkdir()
        for name in pins:
            shutil.copytree(libraries/name, payload/name, symlinks=False)
        shutil.copytree(cs, payload/"FMI", symlinks=False)
        # Generated simulations already carry an RPATH for the compiler runtime,
        # but not the external Modelica LibraryDirectory. Keep the repaired CS
        # library available there too; both copies are relocated/signed alike.
        shutil.copy2(cs/'Resources/Library/darwin64/libModelicaFMI.dylib', prefix/'lib/omc/libModelicaFMI.dylib')
        report['modelica_fmi_runtime_alias'] = 'Contents/Resources/omc/lib/omc/libModelicaFMI.dylib'
        # Ship the recorded GNU Make used by generated simulation builds.
        shutil.copy2('/opt/homebrew/opt/make/bin/gmake', prefix/'bin/make')
        (prefix/'bin/gmake').symlink_to('make')
        shutil.copy2('/opt/homebrew/opt/ninja/bin/ninja', prefix/'bin/ninja')
        cmake = prefix/'libexec/cmake'
        (cmake/'bin').mkdir(parents=True)
        shutil.copy2('/opt/homebrew/opt/cmake/bin/cmake', cmake/'bin/cmake')
        shutil.copytree('/opt/homebrew/opt/cmake/share/cmake', cmake/'share/cmake')
        (prefix/'bin/cmake').symlink_to('../libexec/cmake/bin/cmake')
        run(['/usr/bin/clang++', '-std=c++17', '-O2', '-Wl,-headerpad_max_install_names', project/'native/configure-profile.cpp',
             '-F/opt/homebrew/opt/qtbase/lib', '-I/opt/homebrew/opt/qtbase/lib/QtCore.framework/Headers',
             '-framework', 'QtCore', '-o', app/'Contents/MacOS/configure-profile'], 'build-profile-helper')
        (app/"Contents/Resources/qt.conf").unlink()
        tool = "/opt/homebrew/opt/qtbase/bin/macdeployqt"
        run([tool, app, "-verbose=2", "-no-strip", "-no-codesign", "-libpath="+str(accepted/"lib/omc"),
             "-executable="+str(prefix/"bin/omc"),
             "-executable="+str(prefix/"bin/make"),
             "-executable="+str(prefix/"bin/ninja"),
             "-executable="+str(prefix/"bin/cmake"),
             "-executable="+str(app/"Contents/MacOS/configure-profile"),
             "-qmldir="+str(base/"source-gui-v1.27.2/OMEdit/OMEditLIB/Resources")], "macdeployqt")
        # macdeployqt may refresh platform plugins. Install the verified repaired
        # plugin afterwards, before dependency relocation and signing.
        shutil.copy2(cocoa_plugin, app/'Contents/PlugIns/platforms/libqcocoa.dylib')
        report['cocoa_build'] = cocoa
        frameworks = app/"Contents/Frameworks"
        # Resolve residual installed-prefix paths, including dlopen-only FFI images.
        def mapped(path):
            if path.is_relative_to(accepted):
                return prefix/path.relative_to(accepted)
            if path.is_relative_to(cs):
                return payload/"FMI"/path.relative_to(cs)
            if str(path).startswith("/opt/homebrew/"):
                if ".framework/" in str(path):
                    suffix = re.search(r"([^/]+\.framework/.*)$", str(path)).group(1)
                    return frameworks/suffix
                return frameworks/path.name
            return path

        changes = []
        macho = list(images(app))
        for image in macho:
            load = subprocess.check_output(["/usr/bin/otool", "-l", image], text=True)
            edits = []
            rpaths = set(re.findall(r"^\s*path (.*?) \(offset", load, re.M))
            # The app no longer occupies Applications/App/Contents/MacOS below
            # its compiler prefix. Replace the old layout's relative RPATHs too.
            for old in sorted(rpaths):
                edits += ["-delete_rpath", old]
            for block in re.split(r"Load command \d+\n", load)[1:]:
                kind = re.search(r"^\s*cmd (LC_\w+)$", block, re.M)
                if not kind:
                    continue
                kind = kind.group(1)
                if kind == "LC_ID_DYLIB":
                    identity = str(image.relative_to(frameworks)) if image.is_relative_to(frameworks) and ".framework" in str(image) else image.name
                    edits += ["-id", "@rpath/"+identity]
                elif kind in {"LC_LOAD_DYLIB", "LC_LOAD_WEAK_DYLIB", "LC_REEXPORT_DYLIB", "LC_LOAD_UPWARD_DYLIB"}:
                    old = re.search(r"^\s*name (.*?) \(offset", block, re.M).group(1)
                    if not old.startswith(("/usr/lib/", "/System/Library/")):
                        if old.startswith("@"):
                            framework = re.search(r"([^/]+\.framework/.*)$", old)
                            candidates = ([frameworks/framework.group(1)] if framework else
                                          [prefix/"lib/omc"/Path(old).name, prefix/"lib/omc/ffi"/Path(old).name,
                                           frameworks/Path(old).name, image.parent/Path(old).name])
                            new = next((p for p in candidates if p.is_file()), Path("/UNRESOLVED"))
                        else:
                            new = mapped(Path(old))
                        if not new.is_file() or not new.resolve().is_relative_to(app):
                            raise ValueError(f"Unbundled dependency: {old} from {image}")
                        edits += ["-change", old, "@loader_path/"+os.path.relpath(new, image.parent)]
            if edits:
                run(["/usr/bin/install_name_tool", *edits, image], "relocate")
                changes.append({"image": str(image.relative_to(app)), "edits": edits})
        report["relocation"] = changes
        (app/"Contents/Resources/qt.conf").write_text("[Paths]\nPrefix = .\nLibraries = Frameworks\nPlugins = PlugIns\nQmlImports = Resources/qml\nTranslations = Resources/translations\n")
        info_path = app/"Contents/Info.plist"
        info = plistlib.loads(info_path.read_bytes())
        info.update(CFBundleIdentifier=args.bundle_identifier, CFBundleName="OpenModelica 1.27.2 Preview", LSMinimumSystemVersion="27.2")
        info.pop("CFBundleDocumentTypes", None)  # Do not take over .mo associations.
        info_path.write_bytes(plistlib.dumps(info))
        binary = app/"Contents/MacOS/OMEdit"
        binary.rename(binary.with_name("OMEdit.bin"))
        cli = binary.with_name("omc")
        run(['/usr/bin/clang', '-O2', '-Wall', '-Wextra', '-DOM_LAUNCH_GUI=1', '-DOM_PROFILE_NAME="'+args.profile_name+'"', project/'native/om-launch.c', '-o', binary], 'build-gui-launcher')
        run(['/usr/bin/clang', '-O2', '-Wall', '-Wextra', project/'native/om-launch.c', '-o', cli], 'build-cli-launcher')
        notices = app/"Contents/Resources/Notices"
        shutil.copytree(project/"LICENSES", notices/"LICENSES")
        for name in ["LICENSE", "LICENSE-SCOPE.md", "THIRD_PARTY_NOTICES.md"]:
            shutil.copy2(project/name, notices/name)
        run(["/opt/homebrew/bin/brew", "info", "--json=v2", "--installed"], "homebrew-inventory")
        inventory = json.loads((root/"homebrew-inventory.log").read_text())
        report["homebrew_inventory"] = [{k: f.get(k) for k in ["name", "versions", "license", "urls", "installed"]} for f in inventory["formulae"]]
        (notices/"homebrew-inventory.json").write_text(json.dumps(report["homebrew_inventory"], indent=2)+"\n")
        deployed = set(re.findall(r'/opt/homebrew/(?:opt|Cellar)/([^/\s"\']+)', (root/"macdeployqt.log").read_text()))
        deployed.update({'make', 'cmake', 'ninja'})
        report["bundled_homebrew_formulae"] = [f for f in report["homebrew_inventory"] if f["name"] in deployed]
        (notices/"bundled-homebrew-formulae.json").write_text(json.dumps(report["bundled_homebrew_formulae"], indent=2)+"\n")
        for formula in report["bundled_homebrew_formulae"]:
            source = Path('/opt/homebrew/opt')/formula['name']/'sbom.spdx.json'
            if source.is_file():
                target = notices/'homebrew-sbom'/formula['name']/'sbom.spdx.json'
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        shutil.copyfile(args.cocoa_manifest, notices/'cocoa-build.json')
        report["permission_changes"] = normalize(app)
        # Sign leaves before enclosing frameworks/helper apps and the outer app.
        for image in images(app):
            command = ["/usr/bin/codesign", "--force", "--sign", "-"]
            entitlements = image.parent.parent/"Resources/QtWebEngineProcess.entitlements"
            if image.name == "QtWebEngineProcess" and entitlements.is_file():
                command += ["--entitlements", entitlements]
            run([*command, image], "codesign")
        nested = sorted([p for p in app.rglob("*") if p.is_dir() and not p.is_symlink() and p.suffix in [".framework", ".app"]], key=lambda p: len(p.parts), reverse=True)
        for bundle in nested:
            run(["/usr/bin/codesign", "--force", "--sign", "-", bundle], "codesign")
        run(["/usr/bin/codesign", "--force", "--sign", "-", app], "codesign")
        run(["/usr/bin/codesign", "--verify", "--deep", "--strict", app], "codesign-verify")
        # codesign can create new metadata under the current umask. Audit the final tree.
        report["package_access"] = require_access(app)
        report["protected_unchanged"] = all(hashlib.sha256(p.read_bytes()).hexdigest() == report["protected_before"][str(p)] for p in protected)
        if not report["protected_unchanged"]:
            raise ValueError("Accepted installation changed")
        report.update(status="STAGED; VALIDATION_PENDING", signature="ad-hoc; not notarized",
                      distribution_gaps=["Developer ID/notarization identity not supplied", "Complete transitive source/notice review before external binary distribution", "Fresh-user/second-host package acceptance pending"])
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
        print(report["status"], flush=True)


if __name__ == "__main__":
    main()
