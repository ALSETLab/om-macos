#!/usr/bin/env python3
"""Run the Qt 6.12.0 Cocoa destruction regression against one bundled runtime.

Copy/relocate/sign only test artifacts into a fresh root. The app is read-only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


def output(*args):
    return subprocess.check_output([str(x) for x in args], text=True, stderr=subprocess.STDOUT)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relocate(path, frameworks):
    for old in re.findall(r'^\s*((?:/opt/homebrew/|@loader_path/)[^\s]+\.framework/Versions/A/\w+) ',
                          output('/usr/bin/otool', '-L', path), re.M):
        name = old.rsplit('/', 1)[1]
        output('/usr/bin/install_name_tool', '-change', old,
               f'@rpath/{name}.framework/Versions/A/{name}', path)
    paths = re.findall(r'cmd LC_RPATH\s+cmdsize \d+\s+path (.*?) \(offset',
                       output('/usr/bin/otool', '-l', path))
    for rp in paths:
        if rp != str(frameworks):
            output('/usr/bin/install_name_tool', '-delete_rpath', rp, path)
    if str(frameworks) not in paths:
        output('/usr/bin/install_name_tool', '-add_rpath', frameworks, path)
    output('/usr/bin/codesign', '--force', '--sign', '-', path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['app', 'probe', 'root']:
        parser.add_argument('--'+name, required=True, type=Path)
    parser.add_argument('--plugin', type=Path, help='Built libqcocoa; default: app plugin')
    parser.add_argument('--expect-stale-abort', action='store_true',
                        help='Control run: require SIGABRT with the matching stale-row exception')
    args = parser.parse_args()
    app, root = args.app.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or root.is_relative_to(app) or root.is_relative_to(project):
        parser.error('Use a fresh result root outside the app/repository')
    frameworks = app/'Contents/Frameworks'
    original_plugin = app/'Contents/PlugIns/platforms/libqcocoa.dylib'
    source_plugin = (args.plugin or original_plugin).resolve()
    original_hash = sha(original_plugin)
    root.mkdir(parents=True)
    exe = root/'row-change-probe'
    shutil.copy2(args.probe, exe)
    relocate(exe, frameworks)
    plugins = root/'plugins'
    (plugins/'platforms').mkdir(parents=True)
    plugin = plugins/'platforms/libqcocoa.dylib'
    shutil.copy2(source_plugin, plugin)
    relocate(plugin, frameworks)
    env = dict(os.environ, QT_PLUGIN_PATH=str(plugins), PROBE_PLUGIN_ROOT=str(plugins),
               QT_QPA_PLATFORM_PLUGIN_PATH=str(plugin.parent), DYLD_PRINT_LIBRARIES='1')
    modes = ['tree', 'root', 'materialized', 'stale-destroy-unmaterialized',
             'stale-destroy-materialized']
    records = []
    for index, mode in enumerate(modes):
        logpath = root/f'{index:02}-{mode}.log'
        with logpath.open('x') as log:
            try:
                proc = subprocess.run([str(exe), mode], env=env, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=30)
                code = proc.returncode
            except subprocess.TimeoutExpired:
                code = None
        content = logpath.read_text()
        loaded = [line for line in content.splitlines() if 'dyld[' in line]
        qt_images = [line.rsplit('> ', 1)[-1] for line in loaded
                     if re.search(r'/Qt\w+\.framework/', line)]
        record = {'mode': mode, 'exit': code, 'started': 'ACTIVE:' in content,
                  'expected_plugin_loaded': any(str(plugin) in line for line in loaded),
                  'single_bundled_qt_runtime': bool(qt_images) and all(
                      image.startswith(str(frameworks)+'/') for image in qt_images),
                  'destroy_events': content.count('DESTROY:'),
                  'positive_accessibility_check': 'POSITIVE:' in content,
                  'pass_marker': 'PASS: completed' in content}
        control = args.expect_stale_abort and mode == 'stale-destroy-unmaterialized'
        record['expected_outcome'] = (code == -6 and 'NSRangeException' in content
            and 'beyond bounds for empty array' in content) if control else (
            code == 0 and record['positive_accessibility_check'] and record['pass_marker'])
        records.append(record)
        print(json.dumps(record), flush=True)
    unchanged = sha(original_plugin) == original_hash
    result = {'status': 'PASS' if unchanged and all(
        r['started'] and r['expected_plugin_loaded'] and r['single_bundled_qt_runtime']
        and r['expected_outcome'] for r in records) else 'FAIL',
        'scope': 'Controlled stale-cell fixture; not a natural minimal OMEdit reproducer',
        'expected_control_abort': args.expect_stale_abort, 'original_plugin_unchanged': unchanged,
        'source_plugin_sha256': sha(source_plugin), 'probe_sha256': sha(args.probe), 'runs': records}
    (root/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    raise SystemExit(0 if result['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
