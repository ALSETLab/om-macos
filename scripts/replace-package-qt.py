#!/usr/bin/env python3
"""Replace every Qt framework in a fresh app copy, relocate and sign it ad-hoc.

Supply a compatible private-ABI Qt installation (one prefix or split modules).
This tests the replacement mechanism; it does not build Qt or validate a hardened
Developer ID signature. Existing platform plugins and application code stay fixed.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import runpy
from package_access import normalize, require_access
from source_kit import payload, sha
PROJECT=Path(__file__).resolve().parents[1]
images=runpy.run_path(str(PROJECT/'scripts/build-native-package.py'))['images']
text_sha=runpy.run_path(str(PROJECT/'scripts/inventory-package-components.py'))['text_sha']


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app',type=Path,required=True)
    p.add_argument('--qt-prefix',type=Path,action='append',required=True)
    p.add_argument('--root',type=Path,required=True)
    a=p.parse_args();app=a.app.resolve();root=a.root.resolve()
    if root.exists() or any(root.is_relative_to(x.resolve()) for x in [app,PROJECT,*a.qt_prefix]):p.error('Fresh output outside input trees required')
    frameworks=app/'Contents/Frameworks'
    replacements={}
    for bundle in sorted(frameworks.glob('Qt*.framework')):
        matches={(prefix/'lib'/bundle.name).resolve() for prefix in a.qt_prefix if (prefix/'lib'/bundle.name).is_dir()}
        if len(matches)!=1:raise ValueError('Need exactly one replacement for '+bundle.name)
        replacements[bundle.name]=matches.pop()
    if not replacements:raise ValueError('No Qt frameworks')
    subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',app],check=True)
    before=payload(app);root.mkdir(parents=True);candidate=root/app.name
    shutil.copytree(app,candidate,symlinks=True)
    code_before={str(f.relative_to(app)):text_sha(f) for f in images(app) if not f.is_relative_to(frameworks)}
    log=(root/'commands.log').open('w')
    def run(argv):subprocess.run(list(map(str,argv)),stdout=log,stderr=subprocess.STDOUT,check=True)
    destination=candidate/'Contents/Frameworks'
    records=[]
    for name,source in replacements.items():
        target=destination/name
        shutil.rmtree(target)
        shutil.copytree(source,target,symlinks=True,ignore=shutil.ignore_patterns('Headers','*.prl','*.dSYM'))
        records.append({'framework':name,'input':str(source),'input_code_sha256':text_sha(source/'Versions/A'/name.removesuffix('.framework'))})
    changed=[]
    for file in images(destination):
        if not any(part in replacements for part in file.relative_to(destination).parts):continue
        load=subprocess.check_output(['/usr/bin/otool','-l',file],text=True)
        edits=[]
        for rp in set(re.findall(r'^\s*path (.*?) \(offset',load,re.M)):edits+=['-delete_rpath',rp]
        for block in re.split(r'Load command \d+\n',load)[1:]:
            kind=re.search(r'^\s*cmd (LC_\w+)$',block,re.M)
            if not kind:continue
            if kind.group(1)=='LC_ID_DYLIB':edits+=['-id','@rpath/'+str(file.relative_to(destination))]
            elif kind.group(1) in ['LC_LOAD_DYLIB','LC_LOAD_WEAK_DYLIB','LC_REEXPORT_DYLIB','LC_LOAD_UPWARD_DYLIB']:
                old=re.search(r'^\s*name (.*?) \(offset',block,re.M).group(1)
                if old.startswith(('/usr/lib/','/System/Library/')):continue
                framework=re.search(r'([^/]+\.framework/.*)$',old)
                target=destination/framework.group(1) if framework else destination/Path(old).name
                if not target.is_file() or not target.resolve().is_relative_to(candidate):raise ValueError('Unbundled replacement dependency '+old)
                edits+=['-change',old,'@loader_path/'+os.path.relpath(target,file.parent)]
        if edits:run(['/usr/bin/install_name_tool',*edits,file])
        command=['/usr/bin/codesign','--force','--sign','-']
        entitlement=file.parent.parent/'Resources/QtWebEngineProcess.entitlements'
        if file.name=='QtWebEngineProcess' and entitlement.is_file():command+=['--entitlements',entitlement]
        run([*command,file]);changed.append(str(file.relative_to(candidate)))
    normalize(candidate)
    nested=sorted([x for x in destination.rglob('*') if x.is_dir() and not x.is_symlink() and x.suffix in ['.framework','.app']],key=lambda x:len(x.parts),reverse=True)
    for bundle in nested:run(['/usr/bin/codesign','--force','--sign','-',bundle])
    run(['/usr/bin/codesign','--force','--sign','-',candidate]);run(['/usr/bin/codesign','--verify','--deep','--strict',candidate]);log.close()
    unchanged=all(text_sha(candidate/f)==h for f,h in code_before.items())
    source_unchanged=payload(app)==before
    if not unchanged or not source_unchanged:raise ValueError('Original app or non-Qt code changed')
    result={'status':'STAGED; RUNTIME_VALIDATION_PENDING','scope':__doc__,'app':str(candidate),'frameworks':records,
        'replaced_images':changed,'non_qt_machine_code_unchanged':unchanged,'original_app_payload_unchanged':source_unchanged,
        'access':require_access(candidate),'signature':'ad-hoc; deep strict verified'}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],len(records),'frameworks')


if __name__=='__main__':main()
