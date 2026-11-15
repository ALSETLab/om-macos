#!/usr/bin/env python3
"""Create clean pinned Git checkouts from local object stores for a fresh CLI build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--seed', type=Path, required=True)
    args = parser.parse_args()
    root, seed = args.root.resolve(), args.seed.resolve()
    source = root / 'source-v1.27.2'
    if source.exists() or 'Dropbox' in root.parts:
        parser.error('Source must be new and outside synchronized storage')
    pins = json.loads((PROJECT / 'research/SOURCE-PINS-v1.27.2.json').read_text())
    entries = [dict(path='.', commit=pins['commit'], url='https://github.com/OpenModelica/OpenModelica.git'), *pins['submodules']]
    report = dict(status='RUNNING', method='Fresh local Git clones; no hardlinks, shared alternates, working files or compiled objects', commands=[], repositories=[])
    def run(argv, cwd=root):
        result = subprocess.run(list(map(str, argv)), cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        report['commands'].append(dict(argv=list(map(str, argv)), cwd=str(cwd), exit=result.returncode, output=result.stdout))
        (root / 'source-checkout.json').write_text(json.dumps(report, indent=2)+'\n')
        if result.returncode:
            raise RuntimeError(result.stdout)
        return result.stdout.strip()
    try:
        for entry in entries:
            destination = source / entry['path']
            if entry['path'] != '.':
                destination.parent.mkdir(parents=True, exist_ok=True)
            run(['git', 'clone', '--no-hardlinks', '--no-checkout', seed / entry['path'], destination])
            run(['git', 'checkout', '--detach', entry['commit']], destination)
            run(['git', 'remote', 'set-url', 'origin', entry['url']], destination)
            if run(['git', 'rev-parse', 'HEAD'], destination) != entry['commit']:
                raise ValueError('Wrong pin')
            if (destination / '.gitmodules').exists():
                run(['git', 'submodule', 'init'], destination)
            report['repositories'].append(dict(path=entry['path'], commit=entry['commit'], clean=not run(['git', 'status', '--porcelain'], destination)))
        status = run(['git', 'submodule', 'status', '--recursive'], source)
        if len(status.splitlines()) != 8 or any(line[0] in '+-U' for line in status.splitlines()):
            raise ValueError('Recursive pins not initialized/matched')
        if run(['git', 'status', '--porcelain'], source):
            raise ValueError('Fresh source not clean')
        report.update(status='PASS', recursive_status=status, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    except Exception as error:
        report.update(status='FAIL', error=repr(error))
        raise
    finally:
        (root / 'source-checkout.json').write_text(json.dumps(report, indent=2)+'\n')
    print('PASS: fresh clean root and eight recursive pinned checkouts')


if __name__ == '__main__':
    main()
