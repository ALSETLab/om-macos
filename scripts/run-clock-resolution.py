#!/usr/bin/env python3
"""Run frozen root-coordinate and uninterrupted-clock probes without a runtime repair."""
import argparse,csv,hashlib,itertools,json,math,os,subprocess,sys
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def require(v,m):
    if not v:raise ValueError(m)
def aging(fmu,case_path,out):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    case=json.loads(case_path.read_text());report=dict(status='RUNNING',case=case,observations=[],fmu_sha256=sha(fmu));slave=None
    try:
        md=fmpy.read_model_description(str(fmu));require(md.coSimulation is not None and md.modelExchange is None and md.numberOfContinuousStates==1,'Scalar CS required')
        refs={v.name:v.valueReference for v in md.modelVariables};fmpy.extract(str(fmu),unzipdir=str(out/'unpacked'))
        slave=FMU2Slave(guid=md.guid,unzipDirectory=str(out/'unpacked'),modelIdentifier=md.coSimulation.modelIdentifier,instanceName='aging')
        slave.instantiate(loggingOn=True);origin=case['origin'];warm=origin+case['age'];q=math.ulp(warm)
        ends=[origin+case['age']*n/case['warmup_calls'] for n in range(1,case['warmup_calls']+1)]+[warm+n*q for n in [1,2,4,8,32]]+[warm+.125]
        slave.setupExperiment(startTime=origin,stopTime=ends[-1],tolerance=1e-12);slave.setReal([refs['slope']],[case['slope']]);slave.enterInitializationMode();slave.setReal([refs['u']],[1.]);slave.exitInitializationMode()
        report.update(fmpy=fmpy.__version__,endpoints=ends)
        previous=origin
        with (out/'trajectory.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=['point','end','x','phase'],lineterminator='\n');writer.writeheader()
            for i,end in enumerate([origin]+ends):
                point=previous
                if i:
                    require(end>point and point+(end-point)==end,'Noncontiguous/unrepresentable call')
                    slave.doStep(currentCommunicationPoint=point,communicationStepSize=end-point)
                x=slave.getReal([refs['x']])[0];require(math.isfinite(x),'Nonfinite state');error=abs(x-(.5+case['slope']*(end-origin)))
                writer.writerow(dict(point=point,end=end,x=x,phase='initial' if i==0 else 'warmup' if i<=case['warmup_calls'] else 'tail'));stream.flush()
                report['observations'].append(dict(error=error));previous=end;save(out/'result.json',report)
        slave.terminate();report['status']='PASS' if all(r['error']<=2e-7 for r in report['observations']) else 'NUMERICAL_FAILURE'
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
    for n in ['root','prior']:parser.add_argument('--'+n,type=Path,required=True)
    a=parser.parse_args();root=a.root.resolve();require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT),'Fresh external root required');root.mkdir(parents=True)
    prior=json.loads((a.prior/'summary.json').read_text());spec=json.loads((PROJECT/'research/CLOCK-RESOLUTION-MATRIX.json').read_text())
    report=dict(status='RUNNING',inputs={n:sha(PROJECT/n) for n in ['research/CLOCK-RESOLUTION-MATRIX.json','research/cvode-root-resolution.c','scripts/run-clock-resolution.py']},commands=[],native=[],aging=[],native_libraries=prior['native_libraries'],protected_before={p:sha(Path(p)) for p in prior['protected_before']})
    env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,stdout=None,timeout=60):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as err:
            out=stdout.open('w') if stdout else err
            try:
                try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=out,stderr=err,timeout=timeout).returncode
                except subprocess.TimeoutExpired:code='TIMEOUT'
            finally:
                if stdout:out.close()
        report['commands'].append(dict(argv=list(map(str,argv)),exit=code,log=str(log.relative_to(root)),sha256=sha(log)));save(root/'summary.json',report);return code
    try:
        native=root/'native';native.mkdir();headers=a.prior/'TinyIntervalCS/unpacked/sources/sundials'
        for p,h in report['native_libraries'].items():require(sha(Path(p))==h,'Native archive changed')
        code=execute(['/usr/bin/clang','-O2','-arch','arm64','-I',headers,PROJECT/'research/cvode-root-resolution.c',*report['native_libraries'],'-lm','-o',native/'probe'],native,native/'compile.log');require(code==0,'Native compile failed')
        require(execute(['/usr/bin/otool','-L',native/'probe'],native,native/'linkage.log')==0,'Native linkage inspection failed');report['native_binary_sha256']=sha(native/'probe')
        ns=spec['native_roots']
        for origin,clock,kind,offset in itertools.product(ns['origins'],ns['clock_modes'],ns['root_kinds'],ns['offsets']):
            for repeat in range(2 if origin==1024. and clock=='elapsed' and kind=='time' else 1):
                name=f'o{origin}-{clock}-{kind}-d{offset}'+('-repeat' if repeat else '');folder=native/name;folder.mkdir();case=dict(origin=origin,clock=clock,kind=kind,offset=offset,represented_target=origin+offset,stop=origin+.125);save(folder/'case.json',case)
                code=execute([native/'probe',origin,int(clock=='elapsed'),ns['root_kinds'].index(kind),offset],folder,folder/'worker.log',folder/'trajectory.csv',30)
                report['native'].append(dict(folder=str(folder.relative_to(root)),case=case,repeat=bool(repeat),exit=code,csv_sha256=sha(folder/'trajectory.csv')));save(root/'summary.json',report)
        fmus={'combined-control':prior['builds']['TinyIntervalCS']['control'],'elapsed':prior['builds']['TinyIntervalCS']['alias']};report['fmus']=fmus
        for meta in fmus.values():require(sha(Path(meta['destination']))==meta['destination_sha256'],'PR19 FMU changed')
        fs=spec['fmi_aging']
        for variant,origin,age,slope,calls in itertools.product(fs['variants'],fs['origins'],fs['ages'],fs['slopes'],fs['warmup_calls']):
            for repeat in range(2 if origin==1024. and age==1048576. and slope==1e-6 and calls==128 else 1):
                case=dict(origin=origin,age=age,slope=slope,warmup_calls=calls);name=f'o{origin}-a{age}-d{slope}-n{calls}'+('-repeat' if repeat else '');folder=root/'aging'/variant/name;folder.mkdir(parents=True);save(folder/'case.json',case)
                code=execute([sys.executable,Path(__file__).resolve(),'--aging',fmus[variant]['destination'],folder/'case.json',folder],folder,folder/'worker.log',timeout=30)
                result=json.loads((folder/'result.json').read_text()) if (folder/'result.json').exists() else dict(status='MISSING')
                report['aging'].append(dict(folder=str(folder.relative_to(root)),variant=variant,repeat=bool(repeat),exit=code,**result));save(root/'summary.json',report)
        report['status']='COLLECTED_BOUNDARIES'
    except Exception as error:report.update(status='FAIL',exception=repr(error));raise
    finally:
        report['protected_after']={p:sha(Path(p)) for p in report['protected_before']};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],native=len(report['native']),native_nonzero=sum(c['exit']!=0 for c in report['native']),aging=len(report['aging']),aging_pass=sum(c['status']=='PASS' for c in report['aging'])),indent=2))
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='--aging':sys.exit(aging(*map(Path,sys.argv[2:])))
    main()
