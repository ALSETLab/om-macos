#!/usr/bin/env python3
"""Build a reviewable notice/source inventory without changing a signed preview.

The collected files are evidence and candidate packaging inputs, not a legal
clearance. Source-tree notice collection is deliberately conservative and can
include build/test/platform components absent from the final binaries.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tarfile
import tomllib

NOTICE = re.compile(r'^(?:LICEN[CS]E|COPYING|COPYRIGHT|NOTICE|AUTHORS)(?:[._-].*)?$', re.I)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    args = parser.parse_args()
    app, base, root = args.app.resolve(), args.base.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    protected = [project, app, base, args.sources.resolve()]
    if root.exists() or any(root.is_relative_to(p) for p in protected):
        parser.error('Use a fresh review directory outside the repository and input trees')
    inputs = json.loads((args.sources/'summary.json').read_text())
    if inputs['status'] != 'PASS':
        parser.error('Source recovery must pass before notice collection')
    root.mkdir(parents=True)
    notices = root/'Notices'; notices.mkdir()
    records, crates = [], []

    def save(data, target, provenance):
        target = notices/target
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != data:
                raise ValueError('Conflicting notice: '+str(target))
            return
        target.write_bytes(data)
        records.append({'notice': str(target.relative_to(notices)), 'sha256': sha(data),
                        'bytes': len(data), **provenance})

    def wanted(name):
        return bool(NOTICE.match(name)) or name in [
            'qt_attribution.json', 'README.chromium', 'README.QUICK', 'Copyright.mo',
            'OSMC-License.txt', 'RUNTIME-LICENSE.txt', 'third-party-programs.txt',
            'CopyrightMINPACK.txt']

    def archive_notices(archive, group):
        # Read regular members only; never extract archive paths or symlinks.
        # bsdtar handles GNU Make's lzip input; other inputs use streaming tarfile.
        if archive.suffix == '.lz':
            members = subprocess.check_output(['/usr/bin/tar', '-tf', str(archive)], text=True).splitlines()
            for name in members:
                path = PurePosixPath(name)
                if path.is_absolute() or '..' in path.parts or not wanted(path.name):
                    continue
                data = subprocess.check_output(['/usr/bin/tar', '-xOf', str(archive), name])
                save(data, Path(group)/str(path), {'archive': str(archive), 'member': name})
            return
        with tarfile.open(archive, 'r|*') as stream:
            for member in stream:
                path = PurePosixPath(member.name)
                if (not member.isfile() or path.is_absolute() or '..' in path.parts
                        or not wanted(path.name)):
                    continue
                file = stream.extractfile(member)
                save(file.read(), Path(group)/str(path), {'archive': str(archive), 'member': member.name})

    for item in inputs['inputs']:
        path = Path(item['file'])
        if sha(path.read_bytes()) != item['sha256']:
            raise ValueError('Source archive changed: '+str(path))
        if item['spdx_id'].startswith('SPDXRef-Archive-'):
            archive_notices(path, 'homebrew/'+item['formula'])
            print(item['formula']+': notices collected', flush=True)

    # Preserve local OpenModelica/runtime/Modelica sources' own notices. Git
    # snapshots and modified-source diffs are collected separately, not binaries.
    trees = {'OpenModelica': base/'source-gui-v1.27.2',
             'repaired-OMSimulator': base/'fmi-repair-rebuild-01/source-oms',
             'repaired-FMI-runtime': base/'fmi-repair-rebuild-01/source-fmi-runtime',
             'Modelica-FMI': base/'cs-repair-20261101-01/source-modelica-fmi',
             'packaged-libraries': app/'Contents/Resources/libraries'}
    for name, tree in trees.items():
        for source in sorted(tree.rglob('*')):
            rel = source.relative_to(tree)
            if {'.git', 'target', '__pycache__', 'node_modules'}.intersection(rel.parts):
                continue
            if source.is_file() and not source.is_symlink() and wanted(source.name):
                save(source.read_bytes(), Path(name)/rel, {'source': str(source)})
    cargo = base/'cs-repair-20261101-01/cargo/registry'
    lock = tomllib.loads((trees['Modelica-FMI']/'Cargo.lock').read_text())
    crate_sources = root/'crate-sources'; crate_sources.mkdir()
    for package in lock['package']:
        if not package.get('source', '').startswith('registry+'):
            continue
        name = package['name']+'-'+package['version']
        cached = list((cargo/'cache').glob('*/'+name+'.crate'))
        if len(cached) != 1 or sha(cached[0].read_bytes()) != package['checksum']:
            raise ValueError('Missing/changed locked crate '+name)
        shutil.copy2(cached[0], crate_sources/cached[0].name)
        archive_notices(cached[0], 'rust/'+name)
        expanded = list((cargo/'src').glob('*/'+name+'/Cargo.toml'))
        if len(expanded) != 1:
            raise ValueError('Missing crate metadata '+name)
        metadata = tomllib.loads(expanded[0].read_text())['package']
        crates.append({'name': package['name'], 'version': package['version'],
                       'license': metadata.get('license'), 'license_file': metadata.get('license-file'),
                       'archive_sha256': package['checksum'],
                       'source': 'https://static.crates.io/crates/'+package['name']+'/'+name+'.crate'})
    # This is a lockfile superset, not a claim that every platform/build crate links.
    inventory = {'status': 'COLLECTED; COMPONENT_COVERAGE_REVIEW_REQUIRED', 'scope': __doc__,
                 'notice_count': len(records), 'source_archives': len(inputs['inputs']),
                 'locked_registry_crates': len(crates), 'crates_scope': 'Conservative lockfile superset',
                 'crates': crates, 'notices': records,
                 'remaining': ['Map static/runtime and Chromium compiled components to notices',
                               'Retain exact patched source/build/formula inputs with distribution',
                               'Verify dynamic replacement/relinking and signing instructions',
                               'Review license choices and distribution terms; no blanket BSD grant']}
    (root/'summary.json').write_text(json.dumps(inventory, indent=2)+'\n')
    print('Collected '+str(len(records))+' notices and '+str(len(crates))+' verified crate sources', flush=True)


if __name__ == '__main__':
    main()
