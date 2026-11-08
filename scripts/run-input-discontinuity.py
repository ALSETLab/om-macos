#!/usr/bin/env python3
"""Isolated single-FMU science: exact held inputs, initialization, and restart control.

No accepted installation changes. The exported-runtime experiment is applied only
in the fresh result tree. This is not a general FMI compliance certificate.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
LIMIT = 2e-7


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def worker(fmu, output):
    from fmpy import extract, read_model_description
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    issues = validate_fmu(str(fmu))
    if issues:
        raise ValueError(issues)
    md = read_model_description(str(fmu))
    refs = {v.name:v.valueReference for v in md.modelVariables}
    cases = []
    with tempfile.TemporaryDirectory(prefix='single-fmu-') as folder:
        extract(str(fmu), unzipdir=folder)
        for x0 in [0., 1., -2.]:
            for phase in ['before-initialization', 'during-initialization', 'after-initialization']:
                for h in [.1, .025]:
                    for schedule in ['constant', 'aligned-steps', 'off-grid-held', 'event-aligned', 'alternating', 'sampled-sine']:
                        slave = FMU2Slave(guid=md.guid, unzipDirectory=folder,
                            modelIdentifier=md.coSimulation.modelIdentifier, instanceName='single')
                        record = dict(x0=x0, input_phase=phase, step=h, schedule=schedule)
                        rows = []
                        slave.instantiate()
                        try:
                            u0 = 2.
                            slave.setReal([refs['x0']], [x0])
                            slave.setupExperiment(startTime=0.,stopTime=2.,tolerance=1e-12)
                            if phase == 'before-initialization':
                                slave.setReal([refs['u']], [u0])
                            slave.enterInitializationMode()
                            if phase == 'during-initialization':
                                slave.setReal([refs['u']], [u0])
                            slave.exitInitializationMode()
                            # FMI 2 CS forbids set/get in Step Mode without a
                            # doStep between them (2.0 section 4.2.3). Observe the
                            # initialized output first; set the delayed input at
                            # the first communication point below.
                            initial_u = .5 if phase == 'after-initialization' else u0
                            x,y = slave.getReal([refs['x'],refs['y']])
                            record['initial_observation'] = dict(x=x,y=y,expected_x=x0,expected_y=x0+.25*initial_u)
                            record['initial_max_abs'] = max(abs(x-x0),abs(y-x0-.25*initial_u))
                            grid = [round(n*h,12) for n in range(round(2/h)+1)]
                            switches = [.5,1.2] if schedule == 'aligned-steps' else [.537,1.213]
                            if schedule == 'event-aligned':
                                grid = sorted(set(grid+switches))
                            exact = x0
                            for t,next_t in zip(grid,grid[1:]):
                                u = u0 if schedule=='constant' or t < switches[0]-1e-12 else (-1. if t < switches[1]-1e-12 else .75)
                                if schedule == 'alternating': u = 2. if round(t/h)%2 == 0 else -1.
                                if schedule == 'sampled-sine': u = 2.+math.sin(7*t)
                                slave.setReal([refs['u']], [u])
                                slave.doStep(currentCommunicationPoint=t,communicationStepSize=next_t-t)
                                exact = u+(exact-u)*math.exp(-(next_t-t))
                                x,y = slave.getReal([refs['x'],refs['y']])
                                rows.append(dict(time=next_t,u=u,x=x,y=y,exact_x=exact,exact_y=exact+.25*u))
                            record['trajectory_max_abs'] = max(abs(row[k]-row['exact_'+k]) for row in rows for k in ['x','y'])
                            record['finite'] = all(math.isfinite(row[k]) for row in rows for k in ['x','y'])
                            record['trajectory_pass'] = record['finite'] and record['trajectory_max_abs'] <= LIMIT
                            record['initial_pass'] = record['initial_max_abs'] <= LIMIT
                            record['pass'] = record['trajectory_pass'] and record['initial_pass']
                            slave.terminate()
                        finally:
                            slave.freeInstance()
                        name = f'case-{len(cases):03}.csv'
                        with (output.parent/name).open('w') as f:
                            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
                        record.update(csv=name,csv_sha256=sha(output.parent/name))
                        cases.append(record)
    output.write_text(json.dumps({'cases':cases,'fmu_sha256':sha(fmu),'limit':LIMIT},indent=2)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['root','install','libraries']:
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args(); root=a.root.resolve(); prefix=a.install.resolve()
    if root.exists() or root.is_relative_to(PROJECT) or root.is_relative_to(prefix):
        p.error('Use a fresh external output directory')
    root.mkdir(parents=True)
    env=dict(os.environ,OPENMODELICAHOME=str(prefix),OPENMODELICALIBRARY=str(a.libraries.resolve()),
        PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',CMAKE_GENERATOR='Ninja')
    protected={str(p):sha(p) for p in [prefix/'bin/omc',prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a']}
    report=dict(status='RUNNING',scope=__doc__,criteria={'max_abs':LIMIT},commands=[],protected_before=protected)
    def execute(argv,cwd,log,timeout=300):
        with log.open('w') as f:
            result=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
        report['commands'].append({'argv':list(map(str,argv)),'exit':result.returncode})
        if result.returncode:raise RuntimeError('Failed: '+str(log))
    try:
        export=root/'export';export.mkdir()
        source=PROJECT/'models/InputDiscontinuityCS.mo';shutil.copy2(source,export/source.name)
        report['model_sha256']=sha(source)
        (export/'export.mos').write_text('''loadFile("InputDiscontinuityCS.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU(InputDiscontinuityCS,version="2.0",fmuType="cs",fileNamePrefix="InputDiscontinuityCS",platforms={"static"}); getErrorString();
''')
        execute([prefix/'bin/omc','export.mos'],export,export/'export.log')
        original=export/'InputDiscontinuityCS.fmu'
        helpers=runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))
        rebuilt,repair=helpers['rebuild_with_input_restart'](original,root,execute,str(prefix/'bin/cmake'))
        report['export_local_repair']=repair
        prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        results={}
        for variant, fmu in [('control',original),('input-restart',rebuilt)]:
            out=root/variant;out.mkdir()
            compatible=out/'InputDiscontinuityCS_ARM64.fmu'
            prepare(fmu,compatible)
            execute([sys.executable,Path(__file__).resolve(),'--worker',compatible,out/'cases.json'],out,out/'worker.log',600)
            results[variant]=json.loads((out/'cases.json').read_text())
        report['variants']={name:dict(cases=len(data['cases']),passed=sum(c['pass'] for c in data['cases']),
              trajectory_passed=sum(c['trajectory_pass'] for c in data['cases']),
              initialization_passed=sum(c['initial_pass'] for c in data['cases']),
              worst_trajectory=max(c['trajectory_max_abs'] for c in data['cases']),
              worst_initial=max(c['initial_max_abs'] for c in data['cases'])) for name,data in results.items()}
        report['control_discriminates_repair']=any(not c['pass'] for c in results['control']['cases'])
        report['protected_unchanged']=all(sha(Path(p))==h for p,h in protected.items())
        report['status']='COMPLETED_WITH_FINDINGS' if any(not c['pass'] for c in results['input-restart']['cases']) else 'PASS_REPAIRED_MATRIX'
        if not report['protected_unchanged']:raise ValueError('Protected installation changed')
    except Exception as e:
        report.update(status='FAIL',error=str(e));raise
    finally:
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report.get('variants',{}),indent=2));print(report['status'],flush=True)


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--worker':
        worker(Path(sys.argv[2]),Path(sys.argv[3]))
    else:main()
