#!/usr/bin/env python3
"""Stage a local test kit for a different macOS account without uninstalling tools."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--old-base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    app, output = args.app.resolve(), args.output.resolve()
    if output.exists() or output.is_relative_to(app) or not output.is_relative_to('/Users/Shared'):
        parser.error('Use a new local directory below /Users/Shared')
    project = Path(__file__).resolve().parents[1]
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', app], check=True)
    output.mkdir(parents=True)
    target = output/app.name
    subprocess.run(['/usr/bin/ditto', str(app), str(target)], check=True)
    recipe = output/'recipe'; recipe.mkdir()
    for name in ['scripts', 'models']:
        shutil.copytree(project/name, recipe/name,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    (output/'results').mkdir(mode=0o1777)
    (output/'results').chmod(0o1777)  # Separate users can leave their own reports.
    shell = '''#!/bin/bash
set -euo pipefail
kit="$(cd "$(dirname "$0")" && pwd -P)"
'''+f'''if [[ "$(/usr/bin/id -u)" == {os.getuid()} ]]; then
  echo 'Run this kit from a newly created macOS account, not the preparation account.'
  exit 2
fi
source_app="$kit/"{shlex.quote(app.name)}
target="$HOME/Applications/"{shlex.quote(app.name)}
root="$HOME/Developer/om-package-fresh-user-20261105"
[[ ! -e "$target" && ! -e "$root" ]] || {{ echo 'Test app/output already exists; preserve it and choose a fresh kit/run.'; exit 2; }}
mkdir -p "$HOME/Applications" "$HOME/Developer"
/usr/bin/ditto "$source_app" "$target"
result="$kit/results/$(/usr/bin/id -u)"
mkdir "$result"
export PYTHONDONTWRITEBYTECODE=1
status=0
/usr/bin/python3 -B "$kit/recipe/scripts/check-package-isolation.py" --app "$target" \\
  --old-base {shlex.quote(str(args.old_base.resolve()))} --root "$root" > "$result/run.log" 2>&1 || status=$?
if [[ -f "$root/summary.json" ]]; then cp "$root/summary.json" "$result/summary.json"; fi
chmod 755 "$result"
chmod 644 "$result/run.log"
if [[ -f "$result/summary.json" ]]; then chmod 644 "$result/summary.json"; fi
echo "Native test exit: $status; results: $result"
echo "GUI checklist: $kit/GUI-CHECKLIST.txt"
exit "$status"
'''
    script = output/'run-fresh-user.sh'; script.write_text(shell); script.chmod(0o755)
    subprocess.run(['/bin/bash', '-n', str(script)], check=True)
    (output/'GUI-CHECKLIST.txt').write_text('''Run after the native test, while logged into the new account:

1. In Finder open the copied Preview app under ~/Applications.
2. Confirm ModelicaServices, Complex and Modelica appear in Libraries.
3. Open Install Library. Confirm Name/Version populate; cancel without installing.
4. Open recipe/models/GuiDecay.mo from this kit. Open Documentation View and
   confirm the Native Mac GUI validation heading and equation are visible.
5. Simulation Setup: stop 1, interval 0.01, tolerance 1e-8, four processors,
   CSV output. Use a filename for Result File. Simulate and select x for plotting.
6. Open the app's Contents/Resources/libraries/OpenIPSL 3.1.0/package.mo;
   confirm OpenIPSL appears in Libraries. Installation and loading are separate.
7. Quit normally, reopen, and confirm the app and catalog work again.

Tell Codex which checks passed and any exact errors. Do not dismiss security
warnings through an unrecorded workaround. This is an ad-hoc local preview;
signed/notarized Gatekeeper acceptance is a separate test.

Native results are in this kit's results/<numeric-user-id>/ directory. The
full generated outputs stay in ~/Developer/om-package-fresh-user-20261105.
This is a new-account test on an existing OS, not a clean-machine result.
''')
    record = {'status': 'PREPARED; NEW_ACCOUNT_RUN_PENDING', 'kit': str(output),
              'preparation_uid': os.getuid(), 'app': str(target),
              'original_app_unchanged': True, 'scope': __doc__,
              'requirements': 'New standard local account/login; existing licensed Xcode/SDK; no Homebrew install',
              'compiler_sha256': hashlib.sha256((target/'Contents/Resources/omc/bin/omc').read_bytes()).hexdigest()}
    (output/'kit.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
