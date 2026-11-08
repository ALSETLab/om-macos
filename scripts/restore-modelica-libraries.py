#!/usr/bin/env python3
"""Restore recorded package layouts from clean, exactly pinned Git sources.

No downloads or builds. Existing destination packages are never overwritten.
See docs/LIBRARY-RECOVERY.md; this fallback is not the original install method.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from modelica_profiles import OPENIPSL_PINS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--msl-source', type=Path, required=True)
    parser.add_argument('--openipsl-source', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--openipsl-version', choices=OPENIPSL_PINS, default='3.2.0-dev')
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    metadata = json.loads((repo/'locks/modelica-library-metadata.json').read_text())
    if args.openipsl_version == '3.1.0':
        metadata.pop('OpenIPSL 3.2.0-dev')
        evidence = json.loads((repo/'results/openipsl-3.1.0-20261104/cases.json').read_text())
        metadata['OpenIPSL 3.1.0'] = evidence['library']
    sources = {name: (args.openipsl_source if name.startswith('OpenIPSL ') else args.msl_source).resolve()
               for name in metadata}
    destination = args.destination.expanduser().resolve()
    for source, expected in {(sources[n], m['sha']) for n, m in metadata.items()}:
        actual = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
        dirty = subprocess.check_output(['git', '-C', str(source), 'status', '--porcelain=v1'], text=True)
        if actual != expected or dirty:
            parser.error(f'Expected clean source {expected}: {source}')
    for name, item in metadata.items():
        target = destination/name
        if target.exists() or target.is_symlink():
            parser.error(f'Refusing existing destination: {target}')
        if not (sources[name]/item['path']).exists():
            parser.error(f'Missing source package: {name}')
    destination.mkdir(parents=True, exist_ok=True)
    for name, item in metadata.items():
        source, target = sources[name]/item['path'], destination/name
        if source.is_file():
            target.mkdir()
            shutil.copy2(source, target/'package.mo')
        else:
            shutil.copytree(source, target, symlinks=True)
        (target/'openmodelica.metadata.json').write_text(json.dumps(item, indent=2)+'\n')
        print(f'Restored {name} at {item["sha"]}')
    print('Verify loaded versions and source paths in OMC before acceptance tests.')


if __name__ == '__main__':
    main()
