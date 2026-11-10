#!/usr/bin/env python3
"""Focused scheduled-boundary and large-derivative tests of an opt-in CVODE hint."""
import argparse,csv,hashlib,itertools,json,math,os,runpy,shutil,subprocess,sys,zipfile
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def require(v,m):
    if not v:raise ValueError(m)


def neighbor(t,n):
    for _ in range(abs(n)):t=math.nextafter(t,math.inf if n>=0 else -math.inf)
    return t


def probe(fmu,case_path,out):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    case=json.loads(case_path.read_text());report=dict(status='RUNNING',case=case,observations=[])
    slave=None
    try:
        require(not validate_fmu(str(fmu)), 'FMU validation failed')
        md=fmpy.read_model_description(str(fmu));refs={v.name:v.valueReference for v in md.modelVariables}
        require(md.numberOfContinuousStates==1 and md.coSimulation is not None and md.modelExchange is None,'Expected scalar CS-only')
        require(float(md.defaultExperiment.tolerance)==1e-12,'Tolerance changed')
        fmpy.extract(str(fmu),unzipdir=str(out/'unpacked'))
        slave=FMU2Slave(guid=md.guid,unzipDirectory=str(out/'unpacked'),modelIdentifier=md.coSimulation.modelIdentifier,instanceName='tiny')
        slave.instantiate(loggingOn=True)
        start=case['start'];slave.setupExperiment(startTime=start,stopTime=2048.,tolerance=1e-12)
        names,values=(['slope'],[case['slope']]) if case['kind']=='linear' else (['eventTime'],[1.])
        slave.setReal([refs[n] for n in names],values);slave.enterInitializationMode();slave.setReal([refs['u']],[1.]);slave.exitInitializationMode()
        x=.5; count=0;stamp=-1.;snap=0.;point=start
        with (out/'trajectory.csv').open('w',newline='') as stream:
            fields=['point','end','u','x']+([] if case['kind']=='linear' else ['y','event_count','event_stamp','event_input'])
            writer=csv.DictWriter(stream,fields,lineterminator='\n');writer.writeheader()
            def observe(p,e,u):
                observed=slave.getReal([refs['x']])[0];row=dict(point=p,end=e,u=u,x=observed)
                error=abs(observed-x); event_ok=True
                if case['kind']!='linear':
                    y,es,ei=slave.getReal([refs[n] for n in ['y','eventStamp','eventInput']]);ec=slave.getInteger([refs['eventCount']])[0]
                    row.update(y=y,event_count=ec,event_stamp=es,event_input=ei)
                    error=max(error,abs(y-(x+.25*u)));event_ok=(ec==count and abs(es-stamp)<=1e-14 and ei==snap)
                require(all(math.isfinite(v) for v in row.values()),'Nonfinite output')
                writer.writerow(row);stream.flush()
                report['observations'].append(dict(error=error,event_ok=event_ok));save(out/'result.json',report)
            observe(point,point,1.)
            for target,u in zip(case['endpoints'],case['inputs']):
                h=target-point;end=point+h
                require(h>0 and end==target,'Target is not reproduced exactly by contiguous doStep')
                if case['kind']=='linear':x+=case['slope']*u*h
                else:
                    if count==0 and 1.<=end:
                        stamp=max(point,1.);count=1;snap=u;x=-.75;duration=end-stamp
                    else:duration=h
                    x=u/2+(x-u/2)*math.exp(-2*duration)
                slave.setReal([refs['u']],[u]);slave.doStep(currentCommunicationPoint=point,communicationStepSize=h)
                observe(point,end,u);point=end
            slave.terminate()
        report['status']='PASS' if all(o['error']<=2e-7 and o['event_ok'] for o in report['observations']) else 'NUMERICAL_FAILURE'
    except Exception as e:report.update(status='FAIL',exception=repr(e))
    finally:
        if slave is not None:slave.freeInstance()
        if (out/'trajectory.csv').exists():report['csv_sha256']=sha(out/'trajectory.csv')
        save(out/'result.json',report)
    return 0 if report['status']=='PASS' else 1


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['root','install','libraries','app','baseline']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();prefix=a.install.resolve()
    require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT) and not root.is_relative_to(a.app.resolve()),'Fresh external root required')
    root.mkdir(parents=True)
    spec=json.loads((PROJECT/'research/TINY-STEP-MATRIX.json').read_text())
    protected=json.loads((a.baseline/'summary.json').read_text())['protected_before']
    report=dict(status='RUNNING',commands=[],builds={},cases=[],protected_before={x:sha(Path(x)) for x in protected},
      inputs={str(p.relative_to(PROJECT)):sha(p) for p in [Path(__file__).resolve(),PROJECT/'scripts/patch-tiny-initial-step.py',PROJECT/'scripts/run-coupled-cs.py',PROJECT/'scripts/run-scheduled-event.py',PROJECT/'research/TINY-STEP-MATRIX.json',PROJECT/'models/TinyIntervalCS.mo',PROJECT/'models/ScheduledResetCS.mo']})
    env=dict(os.environ,OPENMODELICAHOME=str(prefix),OPENMODELICALIBRARY=str(a.libraries.resolve()),PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',CMAKE_GENERATOR='Ninja',PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,tolerate=False,timeout=600):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as f:
            try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
            except subprocess.TimeoutExpired:code='TIMEOUT'
        report['commands'].append(dict(argv=list(map(str,argv)),log=str(log.relative_to(root)),exit=code,sha256=sha(log)));save(root/'summary.json',report)
        if code!=0 and not tolerate:raise RuntimeError(str(log))
        return code
    try:
        cmake=prefix/'bin/cmake';prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        helper=runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))['rebuild_with_input_restart']
        patch=runpy.run_path(str(PROJECT/'scripts/patch-tiny-initial-step.py'))['apply']
        artifacts={}
        for name in ['ScheduledResetCS','TinyIntervalCS']:
            modelroot=root/name;export=modelroot/'export';export.mkdir(parents=True)
            shutil.copy2(PROJECT/'models'/(name+'.mo'),export/(name+'.mo'))
            (export/'export.mos').write_text(f'loadFile("{name}.mo"); getErrorString();\nsetCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();\nbuildModelFMU({name},version="2.0",fmuType="cs",fileNamePrefix="{name}",platforms={{"static"}}); getErrorString();\n')
            execute([prefix/'bin/omc','export.mos'],export,export/'export.log');original=export/(name+'.fmu');require(original.exists(),'Export missing')
            for variant in spec['variants']:
                folder=modelroot/variant;folder.mkdir()
                metadata={}
                if variant in ['input','combined']:
                    built,metadata=helper(original,folder,execute,cmake,tiny_initial_step=variant=='combined')
                    sources=folder/('runtime-'+name)/'unpacked/sources'
                else:
                    unpacked=folder/'unpacked';unpacked.mkdir()
                    with zipfile.ZipFile(original) as z:z.extractall(unpacked)
                    sources=unpacked/'sources'
                    if variant=='tiny':
                        metadata=patch(sources/'simulation/solver/cvode_solver.c');(folder/'tiny-initial-step.patch').write_text(metadata.pop('patch_text'))
                    execute([cmake,'-S',sources,'-B',folder/'build','-G','Ninja','-DCMAKE_POLICY_VERSION_MINIMUM=3.5','-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],folder,folder/'configure.log')
                    execute([cmake,'--build',folder/'build','--parallel','4','--target','create_fmu'],folder,folder/'build.log');built=folder/(name+'.fmu')
                ready=folder/(name+'_ARM64.fmu');metadata['alias']=prepare(built,ready);metadata['sources']=str(sources)
                report['builds'][name+'/'+variant]=metadata;artifacts[(name,variant)]=ready
        # Preserve the established worker, adding only an exactly contiguous clock branch.
        before=(PROJECT/'scripts/run-scheduled-event.py').read_text()
        after=before.replace("point = n*h if case['clock']=='indexed' else accumulated-h", "point = (n*h if case['clock']=='indexed' else (rows_end if case['clock']=='contiguous' else accumulated-h))")
        after=after.replace("for n in range(round(spec['stop']/h)):","rows_end = 0.\n            for n in range(round(spec['stop']/h)):")
        after=after.replace('end = point+h','end = point+h\n                rows_end = end')
        require(before!=after,'Clock patch missing');(root/'scheduled-worker.py').write_text(after)
        import difflib
        (root/'contiguous-clock.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/run-scheduled-event.py',tofile='b/scheduled-worker.py')))
        matrix=spec['event_matrix']
        for v,h,clock,event,schedule in itertools.product(spec['variants'],matrix['steps'],matrix['clocks'],matrix['event_times'],matrix['schedules']):
            case_id=f'h{h}-{clock}-e{event}-{schedule}'
            for repeat in range(2 if schedule==matrix['repeat_schedule'] else 1):
                out=root/'scheduled'/v/(case_id+('-repeat' if repeat else ''));out.mkdir(parents=True)
                save(out/'case.json',dict(variant=v,step=h,clock=clock,event_time=event,schedule=schedule,id=case_id))
                code=execute([sys.executable,root/'scheduled-worker.py','--worker',artifacts[('ScheduledResetCS',v)],PROJECT/'research/SCHEDULED-EVENT-MATRIX.json',out/'case.json',out],out,out/'worker.log',True,30)
                result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING')
                report['cases'].append(dict(kind='scheduled',variant=v,repeat=bool(repeat),folder=str(out.relative_to(root)),exit=code,**result))
        for v in spec['variants']:
            for side,offsets in [('post',spec['neighbors']['post_event_endpoint_ulps']),('pre',spec['neighbors']['pre_event_restart_ulps'])]:
                for offset,change in itertools.product(offsets,spec['neighbors']['input_changes']):
                    near=neighbor(1.,offset)
                    endpoints=[.5,.95,near,1.1,1.2] if side=='post' else [.5,near,1.,1.1,1.2]
                    inputs=[1.,1.]+([-1.25]*3 if change else [1.]*3)
                    case=dict(kind='neighbor',start=0.,side=side,offset=offset,change=change,endpoints=endpoints,inputs=inputs)
                    name=f'{side}-{offset}-change{int(change)}';out=root/'neighbor'/v/name;out.mkdir(parents=True);save(out/'case.json',case)
                    code=execute([sys.executable,Path(__file__).resolve(),'--probe',artifacts[('ScheduledResetCS',v)],out/'case.json',out],out,out/'worker.log',True,30)
                    result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING')
                    report['cases'].append(dict(kind='neighbor',variant=v,repeat=False,folder=str(out.relative_to(root)),exit=code,**result))
            for start,ulps,slope in itertools.product(spec['linear_probe']['starts'],spec['linear_probe']['endpoint_ulps'],spec['linear_probe']['slopes']):
                case=dict(kind='linear',start=start,ulps=ulps,slope=slope,endpoints=[neighbor(start,ulps),neighbor(start,32),start+.125],inputs=[1.,-1.,0.])
                out=root/'linear'/v/f's{start}-u{ulps}-d{slope}';out.mkdir(parents=True);save(out/'case.json',case)
                code=execute([sys.executable,Path(__file__).resolve(),'--probe',artifacts[('TinyIntervalCS',v)],out/'case.json',out],out,out/'worker.log',True,30)
                result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING')
                report['cases'].append(dict(kind='linear',variant=v,repeat=False,folder=str(out.relative_to(root)),exit=code,**result))
        report['counts']={kind:{v:dict(total=len(cs),passed=sum(c['status']=='PASS' for c in cs)) for v in spec['variants'] for cs in [[c for c in report['cases'] if c['kind']==kind and c['variant']==v]]} for kind in ['scheduled','neighbor','linear']}
        report['status']='PASS_CANDIDATE' if all(c['status']=='PASS' for c in report['cases'] if c['variant'] in ['tiny','combined']) else 'CANDIDATE_FAILURE'
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:
        report['protected_after']={x:sha(Path(x)) for x in protected};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],counts=report['counts']),indent=2))
    return 0 if report['status']=='PASS_CANDIDATE' and report['protected_unchanged'] else 1


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--probe':sys.exit(probe(*map(Path,sys.argv[2:])))
    else:sys.exit(main())
