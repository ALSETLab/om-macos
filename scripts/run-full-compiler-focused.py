#!/usr/bin/env python3
"""Collect the frozen 58-case exporter matrix using a fresh complete compiler prefix."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import zipfile

PROJECT = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--install', type=Path, required=True)
    parser.add_argument('--libraries', type=Path, required=True)
    parser.add_argument('--packaged-toolchain', action='store_true', help='Use only the selected prefix and system tools for generated builds')
    args = parser.parse_args()
    root, prefix = args.root.resolve(), args.install.resolve()
    if root.exists() or 'Dropbox' in root.parts:
        parser.error('Fresh external root required')
    root.mkdir(parents=True)
    spec = json.loads((PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_text())
    inputs = [Path(__file__), PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json', PROJECT/'scripts/run-discrete-output-repair.py', PROJECT/'scripts/prepare-arm64-fmu.py', *[PROJECT/'models/discrete-output'/(m+'.mo') for m in spec['models']]]
    report = dict(status='RUNNING', prefix=str(prefix), compiler_sha256=sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib'), omc_sha256=sha(prefix/'bin/omc'), inputs={str(p.relative_to(PROJECT)):sha(p) for p in inputs}, cases=[], commands=[])
    env = dict(os.environ, OPENMODELICAHOME=str(prefix), OPENMODELICALIBRARY=str(args.libraries.resolve()), DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer', PATH='/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin', DYLD_PRINT_LIBRARIES='1', PYTHONDONTWRITEBYTECODE='1', CMAKE_GENERATOR='Ninja')
    if args.packaged_toolchain:
        env['PATH'] = str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin'
        env['OM_VALIDATION_PATH'] = env['PATH']
    report['validation_environment'] = {key:env.get(key) for key in ['PATH','OM_VALIDATION_PATH','DEVELOPER_DIR','CMAKE_GENERATOR']}
    def save():
        (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    def execute(argv, folder, log, timeout=240):
        print(str(folder.relative_to(root))+'/'+log, flush=True)
        with (folder/log).open('w') as stream:
            result = subprocess.run(list(map(str, argv)), cwd=folder, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
        report['commands'].append(dict(argv=list(map(str,argv)), cwd=str(folder), log=str((folder/log).relative_to(root)), exit=result.returncode, sha256=sha(folder/log)))
        save()
        if result.returncode:
            raise RuntimeError('Command failed: '+str(folder/log))
    prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
    try:
        cases = [dict(model=m,route=r,repeat=False) for m in spec['models'] for r in spec['routes']]+[dict(model=spec['repeat_model'],route='cs',repeat=True)]
        for case in cases:
            model, route = case['model'], case['route']
            folder = root/(model+'-'+route+('-repeat' if case['repeat'] else ''))
            folder.mkdir()
            shutil.copy2(PROJECT/'models/discrete-output'/(model+'.mo'), folder/(model+'.mo'))
            command = f'simulate({model},startTime=0,stopTime=1.75,numberOfIntervals=14,tolerance=1e-12,outputFormat="csv");' if route=='native' else f'buildModelFMU({model},version="2.0",fmuType="{route}",fileNamePrefix="{model}",platforms={{"static"}});'
            mos = f'loadFile("{model}.mo"); getErrorString();\ncheckModel({model}); getErrorString();\nsetCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode -d=bltdump,failtrace"); getErrorString();\n{command} getErrorString();\n'
            (folder/'run.mos').write_text(mos)
            execute([prefix/'bin/omc','run.mos'],folder,'compiler.log')
            artifact = folder/(model+('_res.csv' if route=='native' else '.fmu'))
            entry = dict(case=case,folder=folder.name,artifact=str(artifact.relative_to(root)),artifact_exists=artifact.exists())
            report['cases'].append(entry)
            if not artifact.exists():
                raise ValueError('Required candidate artifact missing: '+str(artifact))
            entry['artifact_sha256']=sha(artifact)
            if route!='native':
                generated=folder/'generated';generated.mkdir()
                with zipfile.ZipFile(artifact) as z:
                    names=['modelDescription.xml', *['sources/'+model+x for x in ['_FMU.c','_model.h','_05evt.c']]]
                    for name in names:
                        (generated/Path(name).name).write_bytes(z.read(name))
                entry['generated']={p.name:sha(p) for p in generated.iterdir()}
            if route=='cs':
                out=folder/'fmpy';out.mkdir()
                entry['alias']=prepare(artifact,out/(model+'_ARM64.fmu'))
                execute([sys.executable,PROJECT/'scripts/run-discrete-output-repair.py','--worker',out/(model+'_ARM64.fmu'),out],out,'worker.log',30)
                entry['worker_report_sha256']=sha(out/'result.json')
                entry['worker_csv_sha256']=sha(out/'trajectory.csv')
            save()
        if sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib')!=report['compiler_sha256']:
            raise ValueError('Compiler changed')
        report['status']='COLLECTED'
    except Exception as error:
        report.update(status='FAIL',error=repr(error))
        raise
    finally:
        save()
    print('COLLECTED: 58 artifacts and 20 CS workers')

if __name__=='__main__':
    main()
