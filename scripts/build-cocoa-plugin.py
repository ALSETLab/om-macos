#!/usr/bin/env python3
"""Rebuild both accepted Cocoa fixes from verified inputs into a fresh directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--downloads', type=Path, required=True)
    p.add_argument('--developer-dir', type=Path, default=Path('/Applications/Xcode.app/Contents/Developer'))
    p.add_argument('--jobs', type=int, default=4)
    a = p.parse_args()
    root = a.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(project) or a.jobs < 1:
        p.error('Use a fresh external root and a positive job count')
    expected = {'qtbase':'6.12.0_2', 'molten-vk':'1.4.2', 'vulkan-headers':'1.4.363.0'}
    for name, version in expected.items():
        if (Path('/opt/homebrew/opt')/name).resolve().name != version:
            raise ValueError('Recorded private ABI/build headers changed: '+name)
    root.mkdir(parents=True)
    q = root/'qt-cocoa-6.12.0-fix01'
    (q/'downloads').mkdir(parents=True)
    inputs = {}
    for name in ['qtbase-everywhere-src-6.12.0.tar.xz', 'b74d6cb3c5e8418602494ae549b60839d88ef858.patch']:
        shutil.copyfile(a.downloads/name, q/'downloads'/name)
        inputs[name] = sha(q/'downloads'/name)
    env = dict(os.environ, OM_BUILD_ROOT=str(root), DEVELOPER_DIR=str(a.developer_dir.resolve()))
    report = {'status':'RUNNING', 'inputs':inputs, 'installed_build_dependencies':expected,
              'developer_dir':env['DEVELOPER_DIR'], 'commands':[]}
    def run(argv, name, cwd=None):
        argv = list(map(str, argv))
        with (root/(name+'.log')).open('w') as log:
            result = subprocess.run(argv, cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
        report['commands'].append({'argv':argv,'exit':result.returncode})
        if result.returncode:
            raise RuntimeError(name+' failed; inspect preserved log')
    try:
        run([sys.executable,project/'scripts/prepare-qt-cocoa-fix.py'],'prepare')
        patch = project/'patches/qt-6.12.0-accessibility-destroy-event.patch'
        source = q/'qtbase-everywhere-src-6.12.0'
        run(['git','apply','--check',patch],'destroy-patch-check',source)
        run(['git','apply',patch],'destroy-patch',source)
        report['inputs'][patch.name] = sha(patch)
        report['inputs']['CMakeLists.txt'] = sha(q/'CMakeLists.txt')
        run(['/opt/homebrew/bin/cmake','-S',q,'-B',q/'build','-G','Ninja',
             '-DCMAKE_MAKE_PROGRAM=/opt/homebrew/bin/ninja','-DCMAKE_BUILD_TYPE=Release',
             '-DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qtbase','-DCMAKE_OSX_ARCHITECTURES=arm64',
             '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],'configure')
        run(['/opt/homebrew/bin/cmake','--build',q/'build','--parallel',a.jobs],'build')
        plugin = q/'build/plugins/platforms/libqcocoa.dylib'
        report.update(status='PASS', plugin=str(plugin), plugin_sha256=sha(plugin),
                      scope='Both accepted Cocoa fixes only; installed Qt libraries unchanged')
    except Exception as e:
        report.update(status='FAIL',error=str(e))
        raise
    finally:
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(report['status'],flush=True)


if __name__ == '__main__':
    main()
