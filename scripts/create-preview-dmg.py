#!/usr/bin/env python3
"""Create a read-only developer-preview DMG without publishing binaries."""
import argparse
import hashlib
import json
import re
import shutil
from source_kit import verify as verify_source_kit
from package_access import require_access
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True, help="New output directory outside this repository")
    parser.add_argument("--source-kit", type=Path, help="Verified matching source kit to include in the image")
    parser.add_argument("--artifact-name", default="OpenModelica-1.27.2-arm64-DeveloperPreview")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.artifact_name):
        parser.error("Use a single safe artifact basename")
    source_report = verify_source_kit(args.source_kit, args.app) if args.source_kit else None
    access = source_report["app_access"] if source_report else require_access(args.app)
    app, root = args.app.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.is_relative_to(project) or root.exists() or not (app/"Contents/Info.plist").is_file():
        parser.error("Use an existing app and a fresh output directory outside the repository")
    root.mkdir(parents=True)
    report = {"status": "RUNNING", "source_app": str(app), "commands": [],
              "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip(),
              "package_access": access,
              "source_tree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=project, text=True).strip()),
              "release_scope": "Ad-hoc developer preview; GUI acceptance, notarization, transitive notice/source review and fresh-user/second-host acceptance are separate"}

    def run(command, name):
        command = list(map(str, command))
        with (root/(name+".log")).open("w") as log:
            p = subprocess.run(command, cwd=root, stdout=log, stderr=subprocess.STDOUT, timeout=600)
        report["commands"].append({"argv": command, "exit": p.returncode})
        if p.returncode:
            raise RuntimeError(f"{name} failed; inspect {root/(name+'.log')}")

    try:
        run(["/usr/bin/codesign", "--verify", "--deep", "--strict", app], "verify-source-signature")
        volume = root/"volume"
        volume.mkdir()
        if args.source_kit:
            shutil.copyfile(args.source_kit, volume/"SourceKit.tar.gz")
            (volume/"SourceKit.tar.gz.sha256").write_text(source_report["archive_sha256"]+"  SourceKit.tar.gz\n")
            report["source_kit"] = source_report
        run(["/usr/bin/ditto", app, volume/app.name], "copy-app")
        (volume/"Applications").symlink_to("/Applications")
        (volume/"README.txt").write_text("""OpenModelica 1.27.2 Apple Silicon Developer Preview

Native ARM64, tested macOS/SDK 27.2 profile. Xcode/CLT is required to compile
simulations. GNU Make, CMake, Ninja, pinned Modelica sources and the scoped
accepted FMI repairs are included. Original ALSETLab material is BSD-3-Clause;
retain upstream notices in the app's Contents/Resources/Notices directory.

This is an ad-hoc developer-preview artifact, not a notarized release. Local
CLI/numerical results are recorded separately in ALSETLab/om-macos. Final GUI,
fresh-user/second-host and complete transitive license/source review remain
separate requirements. No official OpenModelica distribution is implied.

The app uses its own preview settings/work profile under
~/Library/Application Support/ALSETLab/OpenModelica-1.27.2-preview/.
It does not replace the validated installed-prefix app or take over .mo
associations. The CLI entry is App.app/Contents/MacOS/omc.
""")
        if args.source_kit:
            with (volume/"README.txt").open("a") as readme:
                readme.write("\nSourceKit.tar.gz contains the matching source inputs, local patches, notices,\nrecipes and payload binding. SHA256SUMS and the supplied verifier cover it.\nSource/integrity preparation does not establish complete distribution clearance.\n")
        image = root/(args.artifact_name+".dmg")
        run(["/usr/bin/hdiutil", "create", "-srcfolder", volume, "-volname", "OpenModelica 1.27.2 Preview",
             "-format", "UDZO", "-fs", "HFS+", image], "create-image")
        run(["/usr/bin/hdiutil", "verify", image], "verify-image")
        digest = hashlib.sha256(image.read_bytes()).hexdigest()
        image.with_suffix(".dmg.sha256").write_text(digest+"  "+image.name+"\n")
        report.update(status="CREATED_AND_CHECKSUM_VERIFIED; GUI_AND_RELEASE_GATES_PENDING", image=str(image),
                      bytes=image.stat().st_size, sha256=digest)
    except Exception as error:
        report.update(status="FAIL", error=str(error))
        raise
    finally:
        (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
        print(report["status"], flush=True)


if __name__ == "__main__":
    main()
