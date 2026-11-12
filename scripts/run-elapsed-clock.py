#!/usr/bin/env python3
"""Execute frozen time-origin/event controls and an isolated local-clock candidate."""
import argparse,csv,hashlib,itertools,json,math,os,runpy,subprocess,sys,zipfile
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def require(v,m):
    if not v:raise ValueError(m)
def physical(fmu,case_path,out):
    from fmpy import extract,read_model_description
    from fmpy.fmi2 import FMU2Slave
    case=json.loads(case_path.read_text());md=read_model_description(str(fmu));refs={v.name:v.valueReference for v in md.modelVariables};slave=None
    report=dict(status='RUNNING',case=case,observations=[])
    try:
        require(md.coSimulation is not None and md.modelExchange is None and md.numberOfContinuousStates==1,'Expected scalar CS')
        extract(str(fmu),unzipdir=str(out/'unpacked'));slave=FMU2Slave(guid=md.guid,unzipDirectory=str(out/'unpacked'),modelIdentifier=md.coSimulation.modelIdentifier,instanceName='physical')
        slave.instantiate(loggingOn=True);origin=case['start'];slave.setupExperiment(startTime=origin,stopTime=origin+.125,tolerance=1e-12)
        slave.setReal([refs['origin']],[origin]);slave.enterInitializationMode();slave.setReal([refs['u']],[1.]);slave.exitInitializationMode()
        x=.5;count=0;stamp=-1.;snap=0.;previous=origin;event=origin+.0625
        with (out/'trajectory.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=['point','end','u','x','y','physicalTime','event_count','event_stamp','event_input'],lineterminator='\n');writer.writeheader()
            for i in range(len(case['endpoints'])+1):
                point=previous;end=origin if not i else case['endpoints'][i-1];u=1. if not i else case['inputs'][i-1]
                if i:
                    require(point+(end-point)==end and end>point,'Noncontiguous clock')
                    slave.setReal([refs['u']],[u]);slave.doStep(currentCommunicationPoint=point,communicationStepSize=end-point)
                    begin=point
                    if not count and event<=end:x=-.75;begin=event;count=1;stamp=event;snap=u
                    a=(u+begin-origin)/2-.25;b=(u+end-origin)/2-.25;x=b+(x-a)*math.exp(-2*(end-begin))
                values=slave.getReal([refs[n] for n in ['x','y','physicalTime','eventStamp','eventInput']]);observed=slave.getInteger([refs['eventCount']])[0]
                row=dict(point=point,end=end,u=u,x=values[0],y=values[1],physicalTime=values[2],event_count=observed,event_stamp=values[3],event_input=values[4]);require(all(math.isfinite(v) for v in row.values()),'Nonfinite value')
                writer.writerow(row);stream.flush();error=max(abs(values[0]-x),abs(values[1]-x-.25*u));event_ok=observed==count and abs(values[3]-stamp)<=1e-14 and values[4]==snap and values[2]==end
                report['observations'].append(dict(error=error,event_ok=event_ok));previous=end;save(out/'result.json',report)
        report['status']='PASS' if all(r['error']<=2e-7 and r['event_ok'] for r in report['observations']) else 'NUMERICAL_FAILURE'
    except Exception as e:report.update(status='FAIL',exception=repr(e))
    finally:
        if slave is not None:
            try:slave.freeInstance()
            except Exception:pass
        if (out/'trajectory.csv').exists():report['csv_sha256']=sha(out/'trajectory.csv')
        save(out/'result.json',report)
    return report['status']!='PASS'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ['root','prior','origins','install']:parser.add_argument('--'+n,type=Path,required=True)
    a=parser.parse_args();root=a.root.resolve();prefix=a.install.resolve();require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT),'Fresh external root required');root.mkdir(parents=True)
    prior=json.loads((a.prior/'summary.json').read_text());origins=json.loads((a.origins/'summary.json').read_text())
    inputs=['scripts/run-elapsed-clock.py','scripts/patch-elapsed-clock.py','scripts/run-coupled-cs.py','scripts/run-tiny-step.py','scripts/prepare-arm64-fmu.py','models/PhysicalClockCS.mo','research/cvode-elapsed-root.c','research/ELAPSED-CLOCK-EXPERIMENT.json']
    report=dict(status='RUNNING',inputs={n:sha(PROJECT/n) for n in inputs},cases=[],commands=[],builds={},native=[],protected_before={p:sha(Path(p)) for p in prior['protected_before']})
    env=dict(os.environ,PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',OPENMODELICAHOME=str(prefix),DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',PYTHONDONTWRITEBYTECODE='1',CMAKE_GENERATOR='Ninja')
    def execute(argv,cwd,log,tolerate=False,timeout=180,stdout=None):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as stream:
            out=stdout.open('w') if stdout else stream
            try:
                try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=out,stderr=stream,timeout=timeout).returncode
                except subprocess.TimeoutExpired:code='TIMEOUT'
            finally:
                if stdout:out.close()
        report['commands'].append(dict(argv=list(map(str,argv)),log=str(log.relative_to(root)),exit=code,sha256=sha(log)));save(root/'summary.json',report)
        if code!=0 and not tolerate:raise RuntimeError(str(log))
        return code
    prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare'];patch=runpy.run_path(str(PROJECT/'scripts/patch-elapsed-clock.py'))['apply'];helper=runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))['rebuild_with_input_restart'];cmake=prefix/'bin/cmake';artifacts={}
    try:
        for name in ['TinyIntervalCS','ScheduledResetCS']:
            control=prior['builds'][name+'/combined']['alias'];require(sha(Path(control['destination']))==control['destination_sha256'],'Changed PR17 control');artifacts[name,'control']=Path(control['destination'])
            meta=prior['builds'][name+'/input']['alias'];source=Path(meta['source']);require(sha(source)==meta['source_sha256'],'Changed PR17 source')
            folder=root/name;unpacked=folder/'unpacked';unpacked.mkdir(parents=True)
            with zipfile.ZipFile(source) as z:z.extractall(unpacked)
            repair=patch(unpacked/'sources');(folder/'elapsed-clock.patch').write_text(repair.pop('patch_text'))
            execute([cmake,'-S',unpacked/'sources','-B',folder/'build','-G','Ninja','-DCMAKE_POLICY_VERSION_MINIMUM=3.5','-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],folder,folder/'configure.log')
            execute([cmake,'--build',folder/'build','--parallel','4','--target','create_fmu'],folder,folder/'build.log')
            ready=folder/(name+'_ARM64.fmu');alias=prepare(folder/(name+'.fmu'),ready);artifacts[name,'elapsed']=ready
            report['builds'][name]=dict(source=str(source),source_sha256=sha(source),alias=alias,repair=repair,control=control)
        folder=root/'PhysicalClockCS';export=folder/'export';export.mkdir(parents=True);model=PROJECT/'models/PhysicalClockCS.mo'
        (export/'export.mos').write_text(f'loadFile("{model}"); getErrorString();\nsetCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();\nbuildModelFMU(PhysicalClockCS,version="2.0",fmuType="cs",fileNamePrefix="PhysicalClockCS",platforms={{"static"}}); getErrorString();\n')
        execute([prefix/'bin/omc','export.mos'],export,export/'export.log');original=export/'PhysicalClockCS.fmu';require(original.exists(),'Physical model export failed')
        for v in ['control','elapsed']:
            target=folder/v;target.mkdir();built,repair=helper(original,target,execute,cmake,tiny_initial_step=v=='control',elapsed_clock=v=='elapsed');ready=target/'PhysicalClockCS_ARM64.fmu';alias=prepare(built,ready);artifacts['PhysicalClockCS',v]=ready;report['builds']['PhysicalClockCS/'+v]=dict(source=str(original),source_sha256=sha(original),alias=alias,repair=repair)
        def run(group,name,v,case,label,worker,old=None,repeat=False):
            out=root/group/v/label;out.mkdir(parents=True);save(out/'case.json',case)
            if worker=='scheduled':argv=[sys.executable,a.prior/'scheduled-worker.py','--worker',artifacts[name,v],PROJECT/'research/SCHEDULED-EVENT-MATRIX.json',out/'case.json',out]
            else:argv=[sys.executable,PROJECT/('scripts/run-elapsed-clock.py' if worker=='physical' else 'scripts/run-tiny-step.py'),'--physical' if worker=='physical' else '--probe',artifacts[name,v],out/'case.json',out]
            code=execute(argv,out,out/'worker.log',True,30);result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING')
            record=dict(group=group,variant=v,folder=str(out.relative_to(root)),repeat=repeat,exit=code,**result)
            if old is not None:record['reference_csv']=str(old);record['reference_sha256']=sha(old);record['reference_identical']=(out/'trajectory.csv').read_bytes()==old.read_bytes()
            report['cases'].append(record);save(root/'summary.json',report)
        report['scheduled_worker']={'path':str(a.prior/'scheduled-worker.py'),'sha256':sha(a.prior/'scheduled-worker.py')}
        for v in ['control','elapsed']:
            for c in prior['cases']:
                if c['variant']!='combined':continue
                case=c['case'];kind=c['kind'];label=kind+'-'+Path(c['folder']).name
                run('focused','TinyIntervalCS' if kind=='linear' else 'ScheduledResetCS',v,case,label,'scheduled' if kind=='scheduled' else 'probe',a.prior/c['folder']/'trajectory.csv',c['repeat'])
            for c in origins['cases']:
                if c['variant']=='combined':run('origins','TinyIntervalCS',v,c['case'],Path(c['folder']).name,'probe',a.origins/c['folder']/'trajectory.csv',c['repeat'])
            spec=json.loads((PROJECT/'research/ELAPSED-CLOCK-EXPERIMENT.json').read_text())['physical_time']
            for origin,h,schedule in itertools.product(spec['origins'],spec['steps'],spec['schedules']):
                ends=[origin+min(n*h,.125) for n in range(1,math.ceil(.125/h)+1)];points=[origin]+ends[:-1];event=origin+.0625
                inputs=[-1.25 if (schedule=='before-sample' and end>=event) or (schedule=='after-sample' and point>=event) else 1. for point,end in zip(points,ends)]
                case=dict(kind='physical',start=origin,step=h,schedule=schedule,endpoints=ends,inputs=inputs)
                for repeat in range(2 if schedule=='before-sample' and h==.01 else 1):run('physical','PhysicalClockCS',v,case,f's{origin}-h{h}-{schedule}'+('-repeat' if repeat else ''),'physical',repeat=bool(repeat))
        native=root/'native';native.mkdir();headers=root/'TinyIntervalCS/unpacked/sources/sundials';libs=[prefix/'lib/omc'/('libsundials_'+n+'.a') for n in ['cvode','nvecserial','sunmatrixdense','sunlinsoldense','sunnonlinsolnewton']];report['native_libraries']={str(p):sha(p) for p in libs}
        execute(['/usr/bin/clang','-O2','-arch','arm64','-I',headers,PROJECT/'research/cvode-elapsed-root.c',*libs,'-lm','-o',native/'probe'],native,native/'compile.log')
        execute(['/usr/bin/otool','-L',native/'probe'],native,native/'linkage.log')
        for origin,enabled in itertools.product([0.,1024.],[0,1]):
            name=f's{origin}-root{enabled}';code=execute([native/'probe',origin,enabled],native,native/(name+'.log'),True,30,native/(name+'.csv'));report['native'].append(dict(origin=origin,roots=bool(enabled),exit=code,csv='native/'+name+'.csv',csv_sha256=sha(native/(name+'.csv'))))
        report['status']='PASS_FMU_CANDIDATE' if all(c['status']=='PASS' for c in report['cases'] if c['variant']=='elapsed') and all(c['exit']==0 for c in report['native']) else 'CANDIDATE_FAILURE'
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:
        report['protected_after']={p:sha(Path(p)) for p in report['protected_before']};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],cases=len(report['cases']),candidate_passed=sum(c['status']=='PASS' for c in report['cases'] if c['variant']=='elapsed')),indent=2))
    return report['status']!='PASS_FMU_CANDIDATE'
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='--physical':sys.exit(physical(*map(Path,sys.argv[2:])))
    sys.exit(main())
