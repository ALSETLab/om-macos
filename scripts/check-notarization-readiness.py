#!/usr/bin/env python3
"""Inspect a local preview for signing prerequisites; no keychain changes/uploads."""
import argparse
import json
from pathlib import Path
import plistlib
import re
import subprocess

MAGIC = {bytes.fromhex(x) for x in ['cffaedfe', 'feedfacf', 'cafebabe', 'bebafeca', 'cafebabf', 'bfbafeca']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    args = parser.parse_args()
    app, root = args.app.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(project) or root.is_relative_to(app):
        parser.error('Use a new output directory outside repository/app')
    root.mkdir(parents=True)
    identities = subprocess.run(['/usr/bin/security', 'find-identity', '-v', '-p', 'codesigning'],
                                capture_output=True, text=True, check=True)
    identity_count = len(re.findall(r'^\s*\d+\)\s+[A-F0-9]+\s+"Developer ID Application:',
                                   identities.stdout, re.M))
    records = []
    for path in sorted(app.rglob('*')):
        if not path.is_file() or path.is_symlink():
            continue
        with path.open('rb') as stream:
            if stream.read(4) not in MAGIC:
                continue
        meta = subprocess.run(['/usr/bin/codesign', '-d', '--verbose=4', str(path)],
                              capture_output=True, text=True)
        output = meta.stdout+meta.stderr
        entitlements = subprocess.run(['/usr/bin/codesign', '-d', '--entitlements', '-', str(path)],
                                      capture_output=True)
        ent = plistlib.loads(entitlements.stdout) if entitlements.stdout.startswith(b'<?xml') else {}
        header = subprocess.check_output(['/usr/bin/otool', '-hv', str(path)], text=True)
        executable = bool(re.search(r'\bEXECUTE\b', header))
        records.append({'image': str(path.relative_to(app)), 'metadata_exit': meta.returncode,
                        'hardened_runtime_required': executable,
                        'ad_hoc': 'Signature=adhoc' in output,
                        'developer_id_authority': 'Authority=Developer ID Application:' in output,
                        'hardened_runtime': bool(re.search(r'flags=[^\n]*\bruntime\b', output)),
                        'secure_timestamp': bool(re.search(r'^Timestamp=', output, re.M)),
                        'entitlements': ent})
    report = {'status': 'READY_FOR_CANDIDATE_TESTS' if identity_count and records and all(
                  x['developer_id_authority'] and x['secure_timestamp'] and
                  (not x['hardened_runtime_required'] or x['hardened_runtime'])
                  for x in records) else 'NOT_READY',
              'scope': __doc__, 'developer_id_application_identities': identity_count,
              'images': records,
              'limitations': 'Identity names/keys/account data intentionally omitted. Entitlement suitability, notarization acceptance and Gatekeeper execution still require separate tests.',
              'uploads_performed': False, 'keychain_modified': False}
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='images'}, indent=2))


if __name__ == '__main__':
    main()
