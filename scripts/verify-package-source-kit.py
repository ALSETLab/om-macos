#!/usr/bin/env python3
"""Verify every source-kit checksum and optionally its bound app payload."""
import argparse
import json
from pathlib import Path
from source_kit import verify

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--app', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    report = verify(args.archive, args.app)
    if args.report:
        if args.report.exists():
            parser.error('Report exists; preserve it and choose a fresh path')
        args.report.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
