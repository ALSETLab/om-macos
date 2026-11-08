#!/usr/bin/env python3
"""Recover hash-pinned Homebrew source archives from a preview's recorded SBOMs.

Does not install packages, execute downloaded code or assert license compliance.
Output is deliberately separate from the signed app and repository.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from urllib.parse import urlparse


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--cache', type=Path, action='append', default=[])
    parser.add_argument('--build-formula', action='append', default=[], help='Also retain an installed build-only formula source (not a shipped-component claim)')
    args = parser.parse_args()
    project = Path(__file__).resolve().parents[1]
    app, root = args.app.resolve(), args.root.resolve()
    if root.exists() or root.is_relative_to(project) or root.is_relative_to(app):
        parser.error('Use a new output directory outside the repository and app')
    sboms = app/'Contents/Resources/Notices/homebrew-sbom'
    requests = []
    entries = [(s.parent.name, s, 'bundled') for s in sorted(sboms.glob('*/sbom.spdx.json'))]
    for formula in args.build_formula:
        if not formula or '/' in formula or formula in ['.', '..']:
            parser.error('Use a single Homebrew formula name')
        entries.append((formula, Path('/opt/homebrew/opt')/formula/'sbom.spdx.json', 'build-only'))
    for formula, sbom, role in entries:
        data = json.loads(sbom.read_text())
        # Homebrew Archive/Patch entries identify inputs, unlike build dependencies.
        for package in data.get('packages', []):
            if not package['SPDXID'].startswith(('SPDXRef-Archive-', 'SPDXRef-Patch-')):
                continue
            hashes = [c['checksumValue'] for c in package.get('checksums', []) if c['algorithm'] == 'SHA256']
            url = package.get('downloadLocation', '')
            if not url.startswith('https://') or len(hashes) != 1:
                raise ValueError('Missing source URL/hash: '+package['name'])
            requests.append({'formula': formula, 'role': role, 'name': package['name'],
                             'url': url, 'sha256': hashes[0], 'spdx_id': package['SPDXID']})
    if not requests:
        parser.error('No recorded source inputs found')
    root.mkdir(parents=True)
    caches = [p.expanduser().resolve() for p in args.cache]

    def recover(item):
        item = dict(item)
        suffix = Path(urlparse(item['url']).path).name or 'source'
        target = root/item['formula']/(item['sha256'][:12]+'-'+suffix)
        target.parent.mkdir(exist_ok=True)
        try:
            cached = next((p for cache in caches for p in cache.glob('*'+suffix)
                           if p.is_file() and digest(p) == item['sha256']), None)
            if cached:
                shutil.copy2(cached, target)
                item['method'] = 'verified local cache copy'
            else:
                log = target.with_name(target.name+'.download.log')
                with log.open('w') as stream:
                    subprocess.run(['/usr/bin/curl', '--fail', '--location', '--retry', '1',
                                    '--connect-timeout', '15', '--max-time', '240',
                                    '--output', str(target), item['url']],
                                   stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=510)
                item['method'] = 'downloaded recorded URL'
            actual = digest(target)
            if actual != item['sha256']:
                raise ValueError('SHA256 mismatch: '+actual)
            item.update(status='VERIFIED', file=str(target), bytes=target.stat().st_size)
        except Exception as error:
            item.update(status='FAILED', error=str(error), file=str(target))
        print(item['formula']+' '+item['name']+': '+item['status'], flush=True)
        return item

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(recover, requests))
    report = {'status': 'PASS' if all(x['status'] == 'VERIFIED' for x in results) else 'INCOMPLETE',
              'scope': 'Recorded Homebrew archive/patch recovery only; not complete corresponding-source or legal clearance',
              'inputs': results}
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
