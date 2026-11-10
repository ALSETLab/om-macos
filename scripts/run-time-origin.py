#!/usr/bin/env python3
"""Reduce absolute-time accuracy loss with origin controls and source-bound traces."""
import argparse,difflib,hashlib,itertools,json,os,runpy,subprocess,sys,zipfile
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
NAME='TinyIntervalCS'
FIELDS=['phase','returned','target','tn','last_step','next_step','steps','order','state','internal_state','derivative','estimated_error','weight','flag']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def require(v,m):
    if not v:raise ValueError(m)
def case_value(origin,slope,first,schedule):
    q=2.**-42
    ends=[origin+32*q] if schedule=='constant_single' else [origin+first*q,origin+32*q]
    inputs=[1.]*len(ends)
    if schedule=='replay':ends.append(origin+.125);inputs=[1.,-1.,0.]
    return dict(kind='linear',start=origin,slope=slope,ulps=first,schedule=schedule,endpoints=ends,inputs=inputs)
def name(case):return f"s{case['start']}-d{case['slope']}-n{case['ulps']}-{case['schedule']}"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['root','baseline','install']:p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();prefix=a.install.resolve();baseline=a.baseline.resolve()
    require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT) and not root.is_relative_to(prefix),'Fresh external root required')
    root.mkdir(parents=True);spec=json.loads((PROJECT/'research/TIME-ORIGIN-DIAGNOSIS.json').read_text())
    prior=json.loads((baseline/'summary.json').read_text())
    report=dict(status='RUNNING',cases=[],traces=[],native=[],commands=[],builds={},inputs={str(p.relative_to(PROJECT)):sha(p) for p in [Path(__file__).resolve(),PROJECT/'scripts/run-tiny-step.py',PROJECT/'research/TIME-ORIGIN-DIAGNOSIS.json',PROJECT/'research/cvode-time-trace.c.inc',PROJECT/'research/cvode-time-origin.c']},
      protected_before={p:sha(Path(p)) for p in prior['protected_before']})
    env=dict(os.environ,PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,tolerate=False,timeout=180,stdout=None):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as stream:
            out=stdout.open('w') if stdout is not None else stream
            try:
                try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=out,stderr=stream,timeout=timeout).returncode
                except subprocess.TimeoutExpired:code='TIMEOUT'
            finally:
                if stdout is not None:out.close()
        report['commands'].append(dict(argv=list(map(str,argv)),log=str(log.relative_to(root)),exit=code,sha256=sha(log)));save(root/'summary.json',report)
        if code!=0 and not tolerate:raise RuntimeError(str(log))
        return code
    def run(fmu,case,out):
        out.mkdir(parents=True);save(out/'case.json',case)
        code=execute([sys.executable,PROJECT/'scripts/run-tiny-step.py','--probe',fmu,out/'case.json',out],out,out/'worker.log',True,30)
        result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING')
        return dict(folder=str(out.relative_to(root)),exit=code,**result)
    try:
        source={}
        for v in spec['variants']:
            m=prior['builds'][NAME+'/'+v];fmu=Path(m['alias']['destination']);require(sha(fmu)==m['alias']['destination_sha256'],'Prior FMU changed')
            source[v]=fmu
        report['source_fmus']={v:dict(path=str(p),sha256=sha(p)) for v,p in source.items()}
        for v,origin,slope in itertools.product(spec['variants'],spec['origins'],spec['slopes']):
            cases=[case_value(origin,slope,n,s) for n,s in itertools.product(spec['first_ulps'],['replay','constant_split'])]+[case_value(origin,slope,32,'constant_single')]
            for case in cases:
                for repeat in range(2 if v=='combined' and origin==1024. and case['schedule']=='replay' else 1):
                    result=run(source[v],case,root/'matrix'/v/(name(case)+('-repeat' if repeat else '')))
                    report['cases'].append(dict(variant=v,repeat=bool(repeat),**result));save(root/'summary.json',report)
        selections=[case_value(o,1e12,n,s) for o in spec['origins'] for n,s in [(32,'constant_single'),(4,'replay'),(8,'replay')]]
        prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        original=Path(prior['builds'][NAME+'/combined']['alias']['source']);cmake=prefix/'bin/cmake'
        template=(PROJECT/'research/cvode-time-trace.c.inc').read_text()
        for variant in ['boundary','internal']:
            folder=root/variant;unpacked=folder/'unpacked';unpacked.mkdir(parents=True)
            with zipfile.ZipFile(original) as z:z.extractall(unpacked)
            sourcefile=unpacked/'sources/simulation/solver/cvode_solver.c';before=sourcefile.read_text()
            start=before.index('int cvode_solver_fmi_step(');end=before.index('\n#endif /* OMC_FMI_RUNTIME */',start);block=before[start:end]
            needle='  flag = CVode(cvodeData->cvode_mem,\n               tNext,\n               cvodeData->y,\n               &(solverInfo->currentTime),\n               CV_NORMAL);'
            require(block.count(needle)==1,'Unexpected CVODE call layout')
            if variant=='boundary':call=needle
            else:call='''  do {
    flag = CVode(cvodeData->cvode_mem, tNext, cvodeData->y,
                 &(solverInfo->currentTime), CV_ONE_STEP);
    time_trace(cvodeData, solverInfo, tNext, states[0], "internal", flag);
  } while (flag >= 0 && solverInfo->currentTime < tNext);'''
            block=block.replace(needle,'  time_trace(cvodeData, solverInfo, tNext, states[0], "before", 0);\n'+call+'\n  time_trace(cvodeData, solverInfo, tNext, states[0], "after", flag);')
            after=before[:start]+template+'\n'+block+before[end:];sourcefile.write_text(after)
            (folder/'trace.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/cvode_solver.c',tofile='b/cvode_solver.c')))
            execute([cmake,'-S',unpacked/'sources','-B',folder/'build','-G','Ninja','-DCMAKE_POLICY_VERSION_MINIMUM=3.5','-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],folder,folder/'configure.log')
            execute([cmake,'--build',folder/'build','--parallel','4','--target','create_fmu'],folder,folder/'build.log')
            ready=folder/(NAME+'_ARM64.fmu');metadata=prepare(folder/(NAME+'.fmu'),ready);report['builds'][variant]=dict(alias=metadata,source_before_sha256=hashlib.sha256(before.encode()).hexdigest(),source_after_sha256=sha(sourcefile),patch_sha256=sha(folder/'trace.patch'))
            for case in selections:
                result=run(ready,case,folder/name(case));csv=folder/name(case)/'trajectory.csv';reference=root/'matrix/combined'/name(case)/'trajectory.csv'
                trace=[]
                for line in (folder/name(case)/'worker.log').read_text().splitlines():
                    if line.startswith('TIME_TRACE,'):
                        cells=line.split(',')[1:];require(len(cells)==len(FIELDS),'Trace field count')
                        trace.append({k:v if k=='phase' else float(v) for k,v in zip(FIELDS,cells)})
                report['traces'].append(dict(variant=variant,csv_identical=csv.read_bytes()==reference.read_bytes(),trace=trace,**result));save(root/'summary.json',report)
        native=root/'native';native.mkdir();headers=root/'boundary/unpacked/sources/sundials'
        libs=[prefix/'lib/omc'/('libsundials_'+n+'.a') for n in ['cvode','nvecserial','sunmatrixdense','sunlinsoldense','sunnonlinsolnewton']]
        require(all(p.exists() for p in libs),'Packaged solver archives missing')
        report['native_libraries']={str(p):sha(p) for p in libs}
        execute(['/usr/bin/clang','-O2','-arch','arm64','-I',headers,PROJECT/'research/cvode-time-origin.c',*libs,'-lm','-o',native/'probe'],native,native/'compile.log')
        execute(['/usr/bin/otool','-L',native/'probe'],native,native/'linkage.log')
        for case in selections:
            out=native/name(case);out.mkdir();save(out/'case.json',case)
            code=execute([native/'probe',case['start'],case['slope'],case['schedule'],case['ulps']],out,out/'worker.log',True,30,out/'trajectory.csv')
            report['native'].append(dict(folder=str(out.relative_to(root)),case=case,exit=code,csv_sha256=sha(out/'trajectory.csv')))
        report['status']='DIAGNOSIS_COLLECTED'
    except Exception as error:report.update(status='FAIL',exception=repr(error));raise
    finally:
        report['protected_after']={p:sha(Path(p)) for p in report['protected_before']};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],cases=len(report['cases']),traces=len(report['traces']),native=len(report['native']),trace_identities=all(c['csv_identical'] for c in report['traces'])),indent=2))

if __name__=='__main__':main()
