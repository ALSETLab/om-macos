#!/usr/bin/env python3
"""Prepare fresh GUI/Cocoa and unchanged Modelica-FMI inputs for native packaging."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest(root):
    return {str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['base','cocoa-manifest','modelica-fmi-seed']:
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();base=args.base.resolve();prefix=base/'install-gui-v1.27.2-apple-04'
    original=prefix/'Applications/OMEdit.app';app=prefix/'Applications/OMEdit-QtFix.app'
    cs=base/'cs-repair-20261101-01/install-modelica-fmi/FMI';seed=args.modelica_fmi_seed.resolve()
    if app.exists() or cs.exists():parser.error('Fresh GUI variant and FMI package outputs required')
    cocoa=json.loads(args.cocoa_manifest.read_text());plugin=Path(cocoa['plugin'])
    if cocoa['status']!='PASS' or sha(plugin)!=cocoa['plugin_sha256']:parser.error('Cocoa build does not verify')
    report=dict(status='RUNNING',script_sha256=sha(__file__),source_app=str(original),source_app_sha256=manifest(original),source_fmi=str(seed),source_fmi_sha256=manifest(seed),cocoa_manifest_sha256=sha(args.cocoa_manifest))
    try:
        shutil.copytree(original,app,symlinks=True)
        local=app/'Contents/PlugIns';(local/'platforms').mkdir(parents=True)
        shutil.copy2(plugin,local/'platforms/libqcocoa.dylib')
        (app/'Contents/Resources/qt.conf').write_text(f'''[Paths]
Prefix = /opt/homebrew
Documentation = share/qt/doc
Headers = include
Libraries = lib
LibraryExecutables = share/qt/libexec
Binaries = bin
Plugins = "{local}","/opt/homebrew/share/qt/plugins"
QmlImports = share/qt/qml
ArchData = share/qt
Data = share/qt
Translations = share/qt/translations
''')
        cs.parent.mkdir(parents=True)
        shutil.copytree(seed,cs,symlinks=True)
        if manifest(seed)!=report['source_fmi_sha256'] or manifest(cs)!=report['source_fmi_sha256']:
            raise ValueError('Standalone Modelica-FMI copy differs')
        if manifest(original)!=report['source_app_sha256']:
            raise ValueError('Raw GUI input changed')
        report.update(status='PASS',app=str(app),plugin_sha256=sha(local/'platforms/libqcocoa.dylib'),modelica_fmi=str(cs),modelica_fmi_files=len(report['source_fmi_sha256']),scope='Fresh raw GUI copy with rebuilt two-patch Cocoa plugin; unchanged existing standalone Modelica-FMI package copied as a dependency, not rebuilt')
    except Exception as error:
        report.update(status='FAIL',error=repr(error));raise
    finally:(base/'preview-inputs.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: fresh GUI variant and byte-identical standalone Modelica-FMI dependency')


if __name__=='__main__':main()
