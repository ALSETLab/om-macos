#!/usr/bin/env python3
"""Assemble local, verified source inputs for review before binary distribution.

Preserves pinned upstream Git archives plus local diffs, repaired source copies,
Homebrew archive/patch inputs and conservative Cargo lockfile source coverage.
This inventory does not by itself certify complete corresponding source.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ['app', 'base', 'sources', 'notices', 'root']:
        parser.add_argument('--'+flag, type=Path, required=True)
    args = parser.parse_args()
    base, root = args.base.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    protected = [project, base, args.app.resolve(), args.sources.resolve(), args.notices.resolve()]
    if root.exists() or any(root.is_relative_to(p) for p in protected):
        parser.error('Use a fresh output directory outside the repository and input trees')
    recovery = json.loads((args.sources/'summary.json').read_text())
    notices = json.loads((args.notices/'summary.json').read_text())
    if recovery['status'] != 'PASS' or notices['locked_registry_crates'] == 0:
        parser.error('Verified source and notice recovery required')
    root.mkdir(parents=True)
    sources = root/'sources'; sources.mkdir()
    manifest = []
    for item in recovery['inputs']:
        source = Path(item['file'])
        if hashlib.sha256(source.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError('Changed recovered input '+source.name)
        target = sources/'homebrew'/item['formula']/source.name
        target.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(source, target)
    shutil.copytree(args.notices/'crate-sources', sources/'rust-crates')
    shutil.copy2(base/'cs-repair-20261101-01/source-modelica-fmi/Cargo.lock', sources/'Cargo.lock')

    def git_snapshot(source, name):
        out = sources/name; out.mkdir(parents=True)
        sha = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
        subprocess.run(['git', '-C', str(source), 'archive', '--format=tar.gz',
                        '--output='+str(out/'upstream.tar.gz'), sha], check=True)
        diff = subprocess.check_output(['git', '-C', str(source), 'diff', '--binary', 'HEAD'])
        (out/'local-changes.patch').write_bytes(diff)
        manifest.append({'source': str(source), 'snapshot': name, 'commit': sha,
                         'local_changes': bool(diff), 'scope': 'Tracked Git source and diff; no build output'})

    om = base/'source-gui-v1.27.2'
    git_snapshot(om, 'OpenModelica/root')
    submodules = subprocess.check_output(['git', '-C', str(om), 'submodule', 'status', '--recursive'], text=True)
    for line in submodules.splitlines():
        if line[0] != ' ':
            raise ValueError('Unpinned/uninitialized submodule: '+line)
        path = line.split()[1]
        git_snapshot(om/path, 'OpenModelica/submodules/'+path)
    # Modelica-FMI was recovered as a tarball; preserve its actual repaired source.
    for name, source in [('Modelica-FMI', base/'cs-repair-20261101-01/source-modelica-fmi'),
                         ('repaired-OMSimulator', base/'fmi-repair-rebuild-01/source-oms'),
                         ('repaired-FMI-runtime', base/'fmi-repair-rebuild-01/source-fmi-runtime')]:
        shutil.copytree(source, sources/name,
                        ignore=shutil.ignore_patterns('.git', 'target', '__pycache__', '*.log'))
    shutil.copytree(args.app/'Contents/Resources/libraries', sources/'Modelica-libraries',
                    ignore=shutil.ignore_patterns('*.a', '*.dylib', '*.dll', '*.so', '*.exe',
                                                 'modelica-fmi', '__pycache__', '*.pyc'))
    # Exact installed Homebrew recipes/receipts complement archives and patches.
    formulae = sources/'homebrew-recipes'; formulae.mkdir()
    recorded = json.loads((args.app/'Contents/Resources/Notices/homebrew-inventory.json').read_text())
    recorded = {x['name']: x for x in recorded}
    for name in sorted({x['formula'] for x in recovery['inputs']}):
        cellar = (Path('/opt/homebrew/opt')/name).resolve()
        versions = [x['version'] for x in recorded[name]['installed']]
        if cellar.name not in versions:
            raise ValueError('Installed recipe no longer matches preview: '+name)
        if (cellar/'.brew').is_dir():
            shutil.copytree(cellar/'.brew', formulae/name)
        if (cellar/'INSTALL_RECEIPT.json').is_file():
            (formulae/name).mkdir(exist_ok=True)
            shutil.copy2(cellar/'INSTALL_RECEIPT.json', formulae/name/'INSTALL_RECEIPT.json')
    # Keep the exact local recipe working tree snapshot, including this stage.
    recipe = sources/'recipe'; recipe.mkdir()
    subprocess.run(['git', '-C', str(project), 'archive', '--format=tar.gz',
                    '--output='+str(recipe/'committed-recipe.tar.gz'), 'HEAD'], check=True)
    (recipe/'working-changes.patch').write_bytes(subprocess.check_output(['git', 'diff', 'HEAD'], cwd=project))
    for name in ['scripts', 'native', 'patches', 'locks', 'plans', 'research', 'docs', 'LICENSES', 'models', 'tests']:
        shutil.copytree(project/name, recipe/name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in ['LICENSE', 'LICENSE-SCOPE.md', 'REBUILD.md', 'THIRD_PARTY_NOTICES.md']:
        shutil.copy2(project/name, recipe/name)
    shutil.copytree(args.notices/'Notices', root/'Notices')
    (root/'source-snapshots.json').write_text(json.dumps(manifest, indent=2)+'\n')
    records = []
    for path in sorted(root.rglob('*')):
        if path.is_file() and not path.is_symlink():
            records.append({'file': str(path.relative_to(root)),
                            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'bytes': path.stat().st_size})
    report = {'status': 'ASSEMBLED; COVERAGE_REVIEW_REQUIRED', 'scope': __doc__,
              'git_snapshots': len(manifest), 'homebrew_inputs': len(recovery['inputs']),
              'locked_registry_crates': notices['locked_registry_crates'],
              'modelica_sources': 'Packaged pinned source/assets/metadata included; prebuilt binary libraries omitted, matching FMI source retained separately',
              'files': records, 'external_distribution': 'Not performed; source coverage/license review remains required'}
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='files'}, indent=2), flush=True)


if __name__ == '__main__':
    main()
