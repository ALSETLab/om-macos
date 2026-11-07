#!/usr/bin/env python3
"""Stage a local test kit for a different macOS account without uninstalling tools."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shlex
import shutil
import subprocess
from source_kit import verify as verify_source_kit, payload
from package_access import normalize, require_access


def copied_app_manifest(app, target):
    reference = payload(app)
    if payload(target) != reference:
        raise ValueError('Incomplete shared app copy')
    return {'app_payload': reference, 'access': require_access(target)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--old-base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--developer-dir', type=Path, default=Path('/Applications/Xcode.app/Contents/Developer'))
    parser.add_argument('--run-name', default='om-package-fresh-user-20261105')
    parser.add_argument('--source-kit', type=Path, help='Matching source archive to include for the test account')
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.run_name):
        parser.error("Use a single safe run-directory name")
    app, output = args.app.resolve(), args.output.resolve()
    if output.exists() or output.is_relative_to(app) or not output.is_relative_to('/Users/Shared'):
        parser.error('Use a new local directory below /Users/Shared')
    source_report = verify_source_kit(args.source_kit, app) if args.source_kit else None
    access = source_report['app_access'] if source_report else require_access(app)
    project = Path(__file__).resolve().parents[1]
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', app], check=True)
    output.mkdir(parents=True)
    output.chmod(0o755)
    if args.source_kit:
        shutil.copyfile(args.source_kit, output/'SourceKit.tar.gz')
        (output/'SourceKit.tar.gz').chmod(0o644)
        (output/'SourceKit.tar.gz.sha256').write_text(source_report['archive_sha256']+'  SourceKit.tar.gz\n')
    target = output/app.name
    subprocess.run(['/usr/bin/ditto', str(app), str(target)], check=True)
    recipe = output/'recipe'; recipe.mkdir()
    for name in ['scripts', 'models']:
        shutil.copytree(project/name, recipe/name,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    normalize(recipe)  # Preserve safe app modes and its exact source-kit mode binding.
    manifest = copied_app_manifest(app, target)
    access = manifest['access']  # Bind the actual copied app, after all mutations.
    (output/'copy-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    (output/'copy-manifest.json').chmod(0o644)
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
root="$HOME/Developer/"{shlex.quote(args.run_name)}
[[ ! -e "$target" && ! -e "$root" ]] || {{ echo 'Test app/output already exists; preserve it and choose a fresh kit/run.'; exit 2; }}
result="$kit/results/$(/usr/bin/id -u)"
mkdir "$result"
chmod 755 "$result"
publish_logs() {{
  chmod 755 "$result"
  for log in "$result"/*.log "$result"/*.json; do
    [[ ! -f "$log" ]] || chmod 644 "$log"
  done
}}
trap publish_logs EXIT
mkdir -p "$HOME/Applications" "$HOME/Developer"
if ! /usr/bin/ditto "$source_app" "$target" > "$result/copy-app.log" 2>&1; then
  echo "App copy failed; inspect $result/copy-app.log"
  exit 1
fi
if ! /usr/bin/python3 -B "$kit/recipe/scripts/audit-package-access.py" --app "$target" \\
  --expected-payload "$kit/copy-manifest.json" --report "$result/copy-validation.json" \\
  > "$result/copy-validation.log" 2>&1; then
  echo "App copy integrity/access check failed; native tests were not started."
  cat "$result/copy-validation.log"
  exit 1
fi
if ! /usr/bin/codesign --verify --deep --strict "$target" > "$result/copy-signature.log" 2>&1; then
  echo "Copied app signature failed; inspect $result/copy-signature.log"
  exit 1
fi
export PYTHONDONTWRITEBYTECODE=1
status=0
/usr/bin/python3 -B "$kit/recipe/scripts/check-package-isolation.py" --app "$target" \\
  --old-base {shlex.quote(str(args.old_base.resolve()))} --root "$root" \\
  --developer-dir {shlex.quote(str(args.developer_dir.resolve()))} > "$result/run.log" 2>&1 || status=$?
if [[ -f "$root/summary.json" ]]; then cp "$root/summary.json" "$result/summary.json"; fi
if [[ -d "$root/logs" ]]; then
  mkdir -m 755 "$result/native-logs"
  for log in "$root"/logs/*.log; do
    if [[ -f "$log" ]]; then
      cp "$log" "$result/native-logs/"
      chmod 644 "$result/native-logs/$(basename "$log")"
    fi
  done
fi
chmod 755 "$result"
chmod 644 "$result/run.log"
if [[ -f "$result/summary.json" ]]; then chmod 644 "$result/summary.json"; fi
if [[ "$status" == 0 ]]; then
  mkdir -p "$root/gui/models" "$root/gui/work"
  cp "$kit/recipe/models/GuiDecay.mo" "$root/gui/models/GuiDecay.mo"
fi
echo "Native test exit: $status; results: $result"
echo "GUI checklist: $kit/GUI-CHECKLIST.txt"
exit "$status"
'''
    (output/'SourceKit.tar.gz.sha256').chmod(0o644) if args.source_kit else None
    script = output/'run-fresh-user.sh'; script.write_text(shell); script.chmod(0o755)
    subprocess.run(['/bin/bash', '-n', str(script)], check=True)
    (output/'GUI-CHECKLIST.txt').write_text('''Run after the native test, while logged into the new account:

1. In Finder open the copied Preview app under ~/Applications.
2. Confirm ModelicaServices, Complex and Modelica appear in Libraries.
3. Open Install Library. Confirm Name/Version populate; cancel without installing.
4. Set Options > General > Working Directory to TEST_ROOT/gui/work.
   Open TEST_ROOT/gui/models/GuiDecay.mo (your writable copy). Open Documentation View and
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
full generated outputs stay in TEST_ROOT.
This is a new-account test on an existing OS, not a clean-machine result.
'''.replace('TEST_ROOT', str(Path('~')/'Developer'/args.run_name)))
    record = {'status': 'PREPARED; NEW_ACCOUNT_RUN_PENDING', 'kit': str(output),
              'preparation_uid': os.getuid(), 'app': str(target),
              'original_app_unchanged': True, 'scope': __doc__,
              'requirements': 'New standard local account/login; selected existing developer tools/SDK; no Homebrew install',
              'developer_dir': str(args.developer_dir.resolve()), 'run_name': args.run_name,
              'source_kit': source_report, 'app_access': access,
              'post_copy_checks': ['full payload', 'permission metadata', 'non-owner access', 'deep strict signature'],
              'compiler_sha256': hashlib.sha256((target/'Contents/Resources/omc/bin/omc').read_bytes()).hexdigest()}
    (output/'kit.json').write_text(json.dumps(record, indent=2)+'\n')
    (output/'kit.json').chmod(0o644)
    (output/'GUI-CHECKLIST.txt').chmod(0o644)
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
