#!/usr/bin/env python3
"""Stage a readable copy without modifying signed payload bytes or originals."""
import argparse
import json
from pathlib import Path
import subprocess
from package_access import audit, normalize, require_access
from source_kit import payload

def verify_unchanged_payload(original, app, before):
    if payload(app) != before or payload(original) != before:
        raise ValueError('Copied or original app payload changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['app', 'root']: parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--name', default='OpenModelica 1.27.2 Mini Preview r2.app')
    args = parser.parse_args()
    original, root = args.app.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(project) or root.is_relative_to(original):
        parser.error('Use a fresh external output directory')
    if Path(args.name).name != args.name or not args.name.endswith('.app'):
        parser.error('Use one .app basename')
    before = payload(original)
    before_access = audit(original)
    subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(original)],check=True)
    root.mkdir(parents=True)
    app = root/args.name
    subprocess.run(['/usr/bin/ditto',str(original),str(app)],check=True)
    changes = normalize(app)
    after_access = require_access(app)
    verify_unchanged_payload(original, app, before)
    subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(app)],check=True)
    report={'status':'PASS_METADATA_ONLY; RUNTIME_RERUN_PENDING','app':str(app),
            'original_access':before_access,'access':after_access,'changes':changes,
            'signed_payload_bytes_symlinks_unchanged':True,'original_unchanged':True,
            'signature':'deep strict PASS; no re-signing needed','quarantine':'Not cleared or changed'}
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['changes','original_access']},indent=2))
