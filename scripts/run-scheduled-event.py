#!/usr/bin/env python3
"""Export and test one scheduled internal reset event in fresh CS FMU copies."""
import argparse
import csv
from decimal import Decimal, ROUND_CEILING
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
NAME = 'ScheduledResetCS'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def require(value, message):
    if not value:
        raise ValueError(message)


def change_index(event, step, schedule):
    k = int((Decimal(str(event))/Decimal(str(step))).to_integral_value(rounding=ROUND_CEILING))
    return {'constant':None, 'last-before':k-1, 'first-at-or-after':k, 'next-boundary':k+1}[schedule]


def advance(x, u, duration):
    return u/2+(x-u/2)*math.exp(-2*duration)


def worker(fmu, spec_path, case_path, directory):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    spec, case = json.loads(spec_path.read_text()), json.loads(case_path.read_text())
    report = dict(status='RUNNING', case=case, observations=[], errors=[], fmu_sha256=sha(fmu))
    slave = None
    try:
        require(not validate_fmu(str(fmu)), 'FMU validation failed')
        md = fmpy.read_model_description(str(fmu))
        variables = {v.name:v for v in md.modelVariables}
        require(md.coSimulation is not None and md.modelExchange is None, 'CS-only required')
        require(md.numberOfContinuousStates==1, 'Expected one continuous state')
        require(float(md.defaultExperiment.tolerance)==spec['tolerance'], 'Exported tolerance differs')
        require(variables['eventTime'].causality=='parameter' and variables['eventTime'].variability=='fixed', 'eventTime must be fixed')
        require([v.name for v in md.modelVariables if v.causality=='input']==['u'], 'Expected one input')
        refs = {name:v.valueReference for name,v in variables.items()}
        report['metadata'] = dict(fmpy_version=fmpy.__version__, python=sys.version, guid=md.guid,
            states=md.numberOfContinuousStates, event_indicators=md.numberOfEventIndicators,
            variables=[dict(name=v.name, reference=v.valueReference, type=v.type, causality=v.causality, variability=v.variability) for v in md.modelVariables])
        unpacked = directory/'unpacked'
        fmpy.extract(str(fmu), unzipdir=str(unpacked))
        slave = FMU2Slave(guid=md.guid, unzipDirectory=str(unpacked), modelIdentifier=md.coSimulation.modelIdentifier, instanceName='scheduled')
        slave.instantiate()
        slave.setupExperiment(startTime=0., stopTime=3., tolerance=spec['tolerance'])
        slave.setReal([refs['eventTime']], [case['event_time']])
        slave.enterInitializationMode()
        slave.setReal([refs['u']], [spec['initial_input']])
        slave.exitInitializationMode()
        exact, count, stamp, snapshot, accumulated = .5, 0, -1., 0., 0.
        h, event = case['step'], case['event_time']
        switch = change_index(event, h, case['schedule'])
        path = directory/'trajectory.csv'
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, ['n','point','end','u','x','y','event_count','event_stamp','event_input'], lineterminator='\n')
            writer.writeheader()
            def observe(n, point, end, u):
                x,y,observed_stamp,observed_input = slave.getReal([refs[k] for k in ['x','y','eventStamp','eventInput']])
                observed_count = slave.getInteger([refs['eventCount']])[0]
                row = dict(n=n, point=point, end=end, u=u, x=x, y=y, event_count=observed_count, event_stamp=observed_stamp, event_input=observed_input)
                require(all(math.isfinite(v) for v in row.values()), 'Nonfinite output')
                writer.writerow(row)
                stream.flush()
                error = max(abs(x-exact), abs(y-(exact+.25*u)))
                event_ok = observed_count==count and abs(observed_stamp-stamp)<=spec['event_stamp_max_abs'] and observed_input==snapshot
                report['observations'].append(dict(n=n, max_abs_error=error, expected_count=count, expected_stamp=stamp, expected_input=snapshot, event_pass=event_ok))
                if error>spec['acceptance_max_abs'] or not event_ok:
                    report['errors'].append(dict(n=n, row=row, expected_x=exact, expected_y=exact+.25*u, max_abs_error=error, event_pass=event_ok))
                save(directory/'result.json', report)
            observe(-1, 0., 0., spec['initial_input'])
            for n in range(round(spec['stop']/h)):
                accumulated += h
                point = n*h if case['clock']=='indexed' else accumulated-h
                end = point+h
                u = spec['changed_input'] if switch is not None and n>=switch else spec['initial_input']
                if count==0 and event<=end:
                    stamp, snapshot, count = max(event,point), u, 1
                    exact = advance(-.75, u, end-stamp)
                else:
                    exact = advance(exact, u, end-point)
                slave.setReal([refs['u']], [u])
                slave.doStep(currentCommunicationPoint=point, communicationStepSize=h)
                observe(n, point, end, u)
            slave.terminate()
        report.update(status='PASS' if not report['errors'] else 'NUMERICAL_OR_EVENT_FAILURE',
            csv_sha256=sha(path), points=len(report['observations']),
            max_abs_error=max(o['max_abs_error'] for o in report['observations']),
            event_checks_pass=all(o['event_pass'] for o in report['observations']))
    except Exception as error:
        report.update(status='FAIL', exception=repr(error))
        raise
    finally:
        if slave is not None:
            slave.freeInstance()
        save(directory/'result.json', report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--install', type=Path, required=True)
    parser.add_argument('--libraries', type=Path, required=True)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--spec', type=Path, default=PROJECT/'research/SCHEDULED-EVENT-MATRIX.json')
    args = parser.parse_args()
    root, prefix, app = args.root.resolve(), args.install.resolve(), args.app.resolve()
    require(not root.exists() and not root.is_relative_to(PROJECT) and not root.is_relative_to(app) and 'Dropbox' not in root.parts, 'Use a fresh external unsynchronized root')
    root.mkdir(parents=True)
    spec = json.loads(args.spec.read_text())
    source = PROJECT/'models'/f'{NAME}.mo'
    helper_path = PROJECT/'scripts/run-coupled-cs.py'
    prepare_path = PROJECT/'scripts/prepare-arm64-fmu.py'
    protected = [prefix/'bin/omc', prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a', app/'Contents/MacOS/OMEdit', app/'Contents/MacOS/OMEdit.bin']
    protected += [args.libraries/'FMI/Resources/Library/darwin64'/n for n in ['modelica-fmi','libModelicaFMI.dylib']]
    report = dict(status='RUNNING', commands=[], cases=[], protected_before={str(p):sha(p) for p in protected},
        inputs={str(p.relative_to(PROJECT)):sha(p) for p in [Path(__file__).resolve(), source, args.spec.resolve(), helper_path, prepare_path]},
        base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT,text=True).strip(),
        platform=subprocess.check_output(['sw_vers'],text=True),
        toolchain=subprocess.check_output(['xcodebuild','-version'],text=True))
    env = dict(os.environ, OPENMODELICAHOME=str(prefix), OPENMODELICALIBRARY=str(args.libraries.resolve()),
               PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin', DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',
               CMAKE_GENERATOR='Ninja', PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,tolerate=False,timeout=600):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as stream:
            try:
                code = subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout).returncode
            except subprocess.TimeoutExpired:
                code = 'TIMEOUT'
        report['commands'].append(dict(argv=list(map(str,argv)),log=str(log.relative_to(root)),exit=code,log_sha256=sha(log)))
        save(root/'summary.json',report)
        if code!=0 and not tolerate:
            raise RuntimeError('Command failed: '+str(log))
        return code
    try:
        export = root/'export'
        export.mkdir()
        shutil.copy2(source,export/source.name)
        (export/'export.mos').write_text(f'''loadFile("{source.name}"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU({NAME},version="2.0",fmuType="cs",fileNamePrefix="{NAME}",platforms={{"static"}}); getErrorString();
''')
        execute([prefix/'bin/omc','export.mos'],export,export/'export.log')
        original = export/(NAME+'.fmu')
        require(original.is_file(), 'Export did not create an FMU; inspect export/export.log even if omc exits zero')
        cmake = prefix/'bin/cmake'
        corrected, repair = runpy.run_path(str(helper_path))['rebuild_with_input_restart'](original,root,execute,cmake)
        folder = root/'control-build'
        unpacked = folder/'unpacked'
        unpacked.mkdir(parents=True)
        with zipfile.ZipFile(original) as archive:
            archive.extractall(unpacked)
        execute([cmake,'-S',unpacked/'sources','-B',folder/'build','-G','Ninja',
            '-DCMAKE_POLICY_VERSION_MINIMUM=3.5','-DCMAKE_C_COMPILER=/usr/bin/clang',
            '-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],folder,folder/'configure.log')
        execute([cmake,'--build',folder/'build','--parallel','4','--target','create_fmu'],folder,folder/'build.log')
        trees = {'control':unpacked/'sources','corrected':root/('runtime-'+NAME)/'unpacked/sources'}
        hashes = {v:{str(p.relative_to(tree)):sha(p) for p in tree.rglob('*') if p.is_file()} for v,tree in trees.items()}
        changed = [p for p in sorted(hashes['control'].keys()|hashes['corrected'].keys()) if hashes['control'].get(p)!=hashes['corrected'].get(p)]
        require(changed==['fmi-export/fmu2_model_interface.c'],'Unexpected source differences')
        report.update(repair=repair, source_pair=dict(files=len(hashes['control']),changed=changed,hashes=hashes),fmus={})
        prepare = runpy.run_path(str(prepare_path))['prepare']
        for variant,artifact in [('control',folder/(NAME+'.fmu')),('corrected',corrected)]:
            parent = root/variant
            parent.mkdir()
            fmu = parent/(NAME+'_ARM64.fmu')
            report['fmus'][variant] = prepare(artifact,fmu)
            for h,clock,event,schedule in itertools.product(spec['steps'],spec['clocks'],spec['event_times'],spec['schedules']):
                case_id = f'h{h}-{clock}-e{event}-{schedule}'
                case = dict(variant=variant,step=h,clock=clock,event_time=event,schedule=schedule,id=case_id)
                for repeat in range(2 if schedule==spec['repeat_schedule'] else 1):
                    out = parent/(case_id+('-repeat' if repeat else ''))
                    out.mkdir()
                    save(out/'case.json',case)
                    code = execute([sys.executable,Path(__file__).resolve(),'--worker',fmu,args.spec.resolve(),out/'case.json',out],out,out/'worker.log',True,30)
                    result = json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING_REPORT')
                    report['cases'].append(dict(folder=str(out.relative_to(root)),repeat=bool(repeat),worker_exit=code,**result))
                    save(root/'summary.json',report)
        main_cases = [c for c in report['cases'] if not c['repeat']]
        repeats = [c for c in report['cases'] if c['repeat']]
        lookup = {c['folder']:c for c in main_cases}
        report['repeat_comparisons'] = [dict(main=c['folder'].removesuffix('-repeat'),repeat=c['folder'],
            identical=c.get('csv_sha256') is not None and c['csv_sha256']==lookup[c['folder'].removesuffix('-repeat')].get('csv_sha256')) for c in repeats]
        report['checks'] = dict(main_count=len(main_cases)==spec['expected']['main_cases'],repeat_count=len(repeats)==spec['expected']['repeat_cases'],
            total_points=sum(c.get('points',0) for c in report['cases'])==spec['expected']['total_points'],
            workers_complete=all(c['worker_exit']==0 and c['status'] in ['PASS','NUMERICAL_OR_EVENT_FAILURE'] for c in report['cases']),
            all_cases_pass=all(c['status']=='PASS' for c in report['cases']),repeat_identities=all(c['identical'] for c in report['repeat_comparisons']))
        report['numerical'] = {v:dict(cases=len(selected),passed=sum(c['status']=='PASS' for c in selected),max_abs_error=max((c.get('max_abs_error',0) for c in selected),default=None))
            for v in spec['variants'] for selected in [[c for c in report['cases'] if c.get('case',{}).get('variant')==v]]}
        report['status'] = 'PASS' if all(report['checks'].values()) else 'COMPLETED_WITH_FINDINGS'
    except Exception as error:
        report.update(status='FAIL',exception=repr(error))
        raise
    finally:
        report['protected_after'] = {str(p):sha(p) for p in protected}
        report['protected_unchanged'] = report['protected_before']==report['protected_after']
        if not report['protected_unchanged']:
            report['status']='FAIL'
        save(root/'summary.json',report)
    print(json.dumps({k:report[k] for k in ['status','checks','numerical','protected_unchanged']},indent=2))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        worker(*map(Path,sys.argv[2:]))
    else:
        sys.exit(main())
