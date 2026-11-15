#!/usr/bin/env python3
"""Run established native and FMI regression routes with a selected fresh compiler."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

PROJECT=Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['root','install','libraries','modelica-fmi','app','base']:
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--continue-after-me',type=Path,help='Preserve verified models/ME stages from a previous attempt with the exact same compiler')
    args=parser.parse_args()
    root=args.root.resolve();prefix=args.install.resolve();libraries=args.libraries.resolve();package=args.modelica_fmi.resolve();app=args.app.resolve()
    if root.exists() or 'Dropbox' in root.parts:
        parser.error('Fresh external output root required')
    root.mkdir(parents=True)
    protected=[app/'Contents/Resources/omc/bin/omc',app/'Contents/Resources/omc/lib/omc/libOpenModelicaFMIRuntimeC.a',app/'Contents/Resources/omc/lib/omc/libOpenModelicaCompiler.dylib',app/'Contents/MacOS/OMEdit',app/'Contents/MacOS/OMEdit.bin',*[package/'Resources/Library/darwin64'/n for n in ['modelica-fmi','libModelicaFMI.dylib']]]
    report=dict(status='RUNNING',prefix=str(prefix),compiler_sha256=sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib'),omc_sha256=sha(prefix/'bin/omc'),protected_before={str(p):sha(p) for p in protected},inputs={str(p.relative_to(PROJECT)):sha(p) for p in [*sorted((PROJECT/'scripts').glob('*.py')),*sorted((PROJECT/'models').glob('*.mo')),*sorted((PROJECT/'models').glob('*.mos'))]},stages=[],scope='Broader established numerical regression with fresh exports, native binaries and wrappers; existing pinned libraries/FMPy/Modelica-FMI reused. Coupled runtime helper remains FMU-local.')
    env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',OPENMODELICAHOME=str(prefix),OPENMODELICALIBRARY=str(libraries),PATH='/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',PYTHONDONTWRITEBYTECODE='1',DYLD_PRINT_LIBRARIES='1',CMAKE_GENERATOR='Ninja')
    def save():
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(name,script,argv,summary):
        command=[sys.executable,str(PROJECT/'scripts'/script),*map(str,argv)]
        item=dict(name=name,command=command,summary=str(summary.relative_to(root)));report['stages'].append(item);save();start=time.monotonic()
        with (root/(name+'.log')).open('w') as stream:
            result=subprocess.run(command,cwd=PROJECT,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=1500)
        item.update(exit=result.returncode,seconds=round(time.monotonic()-start,3),log_sha256=sha(root/(name+'.log')))
        if summary.exists():item.update(status=json.loads(summary.read_text())['status'],summary_sha256=sha(summary))
        save()
        if result.returncode or item.get('status')!='PASS':raise RuntimeError(name+' failed')
        print(name+': PASS',flush=True)
    common=['--install',prefix,'--libraries',libraries]
    reference=root/'me-export/native/result.csv'
    try:
        if args.continue_after_me:
            previous=args.continue_after_me.resolve()
            prior=json.loads((previous/'summary.json').read_text())
            if prior['compiler_sha256']!=report['compiler_sha256'] or prior['omc_sha256']!=report['omc_sha256']:
                raise ValueError('Continuation compiler differs')
            report['continuation']=dict(directory=str(previous),summary_sha256=sha(previous/'summary.json'),scope='Reuse completed models/ME evidence only; rerun all CS stages in fresh outputs with selected standalone Modelica-FMI dependency')
            for name in ['models','me-export']:
                stage=next(s for s in prior['stages'] if s['name']==name)
                summary=previous/stage['summary']
                if stage.get('status')!='PASS' or stage['exit']!=0 or sha(summary)!=stage['summary_sha256'] or sha(previous/(name+'.log'))!=stage['log_sha256']:
                    raise ValueError('Prior stage not a bound pass: '+name)
                report['stages'].append(dict(stage,summary=str(summary),preserved_completed_stage=True))
            reference=previous/'me-export/native/result.csv'
            report['continuation']['reference_sha256']=sha(reference)
            save()
        else:
            run('models','check-openipsl.py',['--root',root/'models',*common],root/'models/summary.json')
            run('me-export','run-fmi-validation.py',['--root',root/'me-export',*common],root/'me-export/summary.json')
        run('cs-build','build-cs-controls.py',['--root',root/'cs-controls','--modelica-fmi',package,*common],root/'cs-controls/summary.json')
        run('cs-repeat','check-cs-repairs.py',['--root',root/'cs-controls','--reference',reference,'--output',root/'cs-repeat'],root/'cs-repeat/summary.json')
        run('cs-only','run-cs-only-acceptance.py',['--base',args.base,'--root',root/'cs-only','--modelica-fmi',package,'--reference',reference,*common],root/'cs-only/summary.json')
        run('coupled','run-coupled-cs.py',['--base',args.base,'--root',root/'coupled','--install',prefix,'--modelica-fmi',package,'--app',app,'--restart-input-solver'],root/'coupled/summary.json')
        report['protected_after']={str(p):sha(p) for p in protected}
        if report['protected_after']!=report['protected_before']:raise ValueError('Protected installation changed')
        if sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib')!=report['compiler_sha256']:raise ValueError('Compiler changed')
        report['status']='PASS'
    except Exception as error:
        report.update(status='FAIL',error=repr(error));raise
    finally:
        save()
    print('PASS: all six broader regression stages')

if __name__=='__main__':
    main()
