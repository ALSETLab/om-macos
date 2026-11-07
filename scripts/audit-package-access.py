#!/usr/bin/env python3
"""Reject unreadable preview entries and optionally verify a copied payload."""
import argparse
import json
from pathlib import Path
from package_access import audit
from source_kit import payload

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--expected-payload', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    report = audit(args.app)
    if args.expected_payload:
        reference = json.loads(args.expected_payload.read_text())
        report['payload_match'] = payload(args.app) == reference['app_payload']
        report['mode_manifest_match'] = report['mode_manifest_sha256'] == reference['access']['mode_manifest_sha256']
        if not report['payload_match'] or not report['mode_manifest_match']:
            report['status'] = 'FAIL'
    if args.report:
        if args.report.exists(): parser.error('Report exists; preserve it')
        args.report.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['status'] == 'PASS' else 1)
