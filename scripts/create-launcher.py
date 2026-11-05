#!/usr/bin/env python3
"""Create a named Finder launcher for an existing validated installation."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shlex
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New .app path, e.g. under ~/Applications")
    parser.add_argument("--name", default="OpenModelica 1.27.2 Validated")
    args = parser.parse_args()
    base, output = args.base.expanduser().resolve(), args.output.expanduser().resolve()
    prefix = base/"install-gui-v1.27.2-apple-04"
    target = prefix/"Applications/OMEdit-QtFix.app"
    libraries = base/"libraries"
    working = base/"gui-acceptance"
    qt = Path("/opt/homebrew/opt/qtbase/lib/QtCore.framework/Versions/A/QtCore")
    protected = [prefix/"bin/omc", target/"Contents/MacOS/OMEdit",
                 target/"Contents/PlugIns/platforms/libqcocoa.dylib", qt,
                 Path("/opt/homebrew/opt/qtbase/lib/QtGui.framework/Versions/A/QtGui")]
    if output.exists() or output.suffix != ".app":
        parser.error("--output must be a new .app path; existing installations are never replaced")
    if not all(p.is_file() for p in protected) or not libraries.is_dir() or not working.is_dir():
        parser.error("The validated compiler, app/plugin, Qt and library/working directories must exist")
    hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    contents = output/"Contents"
    (contents/"MacOS").mkdir(parents=True)
    (contents/"Resources").mkdir()
    info = {"CFBundleExecutable": "launch", "CFBundleIdentifier": "org.alsetlab.om-macos.validated-launcher",
            "CFBundleName": args.name, "CFBundleDisplayName": args.name,
            "CFBundlePackageType": "APPL", "CFBundleVersion": "1.0", "CFBundleShortVersionString": "1.0",
            "CFBundleIconFile": "omedit.icns", "LSUIElement": True, "LSMinimumSystemVersion": "27.2"}
    (contents/"Info.plist").write_bytes(plistlib.dumps(info))
    shutil.copy2(target/"Contents/Resources/omedit.icns", contents/"Resources/omedit.icns")
    quote = shlex.quote
    checks = "\n".join(f'actual=$(/usr/bin/shasum -a 256 {quote(path)})\n'
                       f'[[ "${{actual%% *}}" == {quote(sha)} ]] || {{ echo "Validated dependency changed; rebuild/revalidate launcher."; exit 1; }}'
                       for path, sha in hashes.items())
    library_path = str(libraries)+":"+str(Path.home()/".openmodelica/libraries")
    command = ["/usr/bin/open", "-a", str(target),
               "--env", "OPENMODELICAHOME="+str(prefix),
               "--env", "OPENMODELICALIBRARY="+library_path,
               "--env", "DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer",
               "--env", "PATH=/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"]
    shell = '''#!/bin/bash
set -euo pipefail
logdir="$HOME/Library/Logs/ALSETLab-OpenModelica"
mkdir -p "$logdir"
exec >> "$logdir/launcher.log" 2>&1
/bin/date -u '+%Y-%m-%dT%H:%M:%SZ launcher start'
'''+checks+f'''
while IFS= read -r pid; do
  running=$(/bin/ps -p "$pid" -o comm= || true)
  [[ -z "$running" || "$running" == {quote(str(target/'Contents/MacOS/OMEdit'))} ]] || {{ echo "Another OMEdit installation is running. Quit it normally before using this launcher."; exit 1; }}
done < <(/usr/bin/pgrep -x 'OMEdit(\\.bin)?' || true)
'''+"\ncd "+quote(str(working))+"\necho 'Opening validated OMEdit target'\nexec "+shlex.join(command)+' --args "$@"\n'
    executable = contents/"MacOS/launch"
    executable.write_text(shell)
    executable.chmod(0o755)
    record = {"status": "CREATED; COLD_LAUNCH_VALIDATION_PENDING", "launcher": str(output), "target": str(target),
              "environment_library_path": library_path, "working_directory": str(working), "protected_sha256": hashes,
              "behavior": "Open exact app path; reuse existing instance. Launch-time hashes guard compiler/app/plugin/Qt private ABI. Existing OMEdit preferences remain in effect and can override environment library/working paths.",
              "scope": "Local launcher only, not a relocatable app or signed distribution; original installation unchanged"}
    (contents/"Resources/launcher.json").write_text(json.dumps(record, indent=2)+"\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
