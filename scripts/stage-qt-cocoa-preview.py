#!/usr/bin/env python3
"""Stage an isolated Cocoa plugin repair in a copy of a relocated preview app."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re
import shutil
import subprocess


def output(*args):
    return subprocess.check_output([str(x) for x in args], text=True, stderr=subprocess.STDOUT)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(app):
    return {str(p.relative_to(app)): ('link', str(p.readlink())) if p.is_symlink()
            else ('file', sha(p)) for p in app.rglob('*') if p.is_file() or p.is_symlink()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['app', 'plugin', 'root']:
        parser.add_argument('--'+name, required=True, type=Path)
    parser.add_argument('--name', default='OpenModelica 1.27.2 A11y Candidate.app')
    args = parser.parse_args()
    app, root = args.app.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or any(root.is_relative_to(p) for p in [app, project]):
        parser.error('Use a fresh output root outside app/repository')
    if Path(args.name).name != args.name or not args.name.endswith('.app'):
        parser.error('--name must be a single .app basename')
    output('/usr/bin/codesign', '--verify', '--deep', '--strict', app)
    before = inventory(app)
    root.mkdir(parents=True)
    candidate = root/args.name
    output('/usr/bin/ditto', app, candidate)
    relative_plugin = 'Contents/PlugIns/platforms/libqcocoa.dylib'
    plugin = candidate/relative_plugin
    shutil.copyfile(args.plugin, plugin)
    for old in re.findall(r'^\s*(/opt/homebrew/[^\s]+\.framework/Versions/A/\w+) ',
                          output('/usr/bin/otool', '-L', plugin), re.M):
        name = old.rsplit('/', 1)[1]
        output('/usr/bin/install_name_tool', '-change', old,
               f'@loader_path/../../Frameworks/{name}.framework/Versions/A/{name}', plugin)
    for rp in re.findall(r'cmd LC_RPATH\s+cmdsize \d+\s+path (.*?) \(offset',
                         output('/usr/bin/otool', '-l', plugin)):
        output('/usr/bin/install_name_tool', '-delete_rpath', rp, plugin)
    dependencies = output('/usr/bin/otool', '-L', plugin)
    if '/opt/homebrew/' in dependencies:
        raise ValueError('Homebrew dependency remains in staged plugin')
    output('/usr/bin/codesign', '--force', '--sign', '-', plugin)
    output('/usr/bin/codesign', '--force', '--sign', '-', candidate)
    output('/usr/bin/codesign', '--verify', '--deep', '--strict', candidate)
    after = inventory(candidate)
    changed = [p for p in before if before[p] != after.get(p)]
    entry = 'Contents/MacOS/'+plistlib.loads((app/'Contents/Info.plist').read_bytes())['CFBundleExecutable']
    permitted = {entry, 'Contents/_CodeSignature/CodeResources', relative_plugin}
    if before.keys() != after.keys() or set(changed)-permitted:
        raise ValueError('Unexpected payload changes: '+str(changed))
    def code(path):
        return '\n'.join(output('/usr/bin/otool', '-s', '__TEXT', '__text', path).splitlines()[1:])
    if code(app/entry) != code(candidate/entry) or inventory(app) != before:
        raise ValueError('Entry machine code or original app changed')
    report = {'status': 'STAGED; GUI_AND_NUMERICAL_PENDING', 'candidate': str(candidate),
              'original': str(app), 'original_unchanged': True, 'entry_text_unchanged': True,
              'changed_files': changed, 'original_plugin_sha256': sha(app/relative_plugin),
              'candidate_plugin_sha256': sha(plugin), 'signature': 'ad-hoc; deep strict passes',
              'scope': 'Cocoa-only rebuild; original bundled Qt and OpenModelica unchanged'}
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    (root/'original-payload.json').write_text(json.dumps(before, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
