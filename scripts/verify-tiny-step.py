#!/usr/bin/env python3
"""Independent Decimal reference and source/provenance audit for tiny-step trials."""
import argparse,csv,hashlib,json,math,re,zipfile
from decimal import Decimal,localcontext,ROUND_CEILING
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def D(x):return Decimal.from_float(float(x))
def require(v,m):
    if not v:raise ValueError(m)
def neighbor(t,n):
    for _ in range(abs(n)):t=math.nextafter(t,math.inf if n>0 else -math.inf)
    return t

def main():
    p=argparse.ArgumentParser()
    for name in ['root','baseline','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh report required')
    s=json.loads((root/'summary.json').read_text());spec=json.loads((PROJECT/'research/TINY-STEP-MATRIX.json').read_text())
    report=dict(status='RUNNING',cases=[],source_checks=[],script_sha256=sha(Path(__file__)))
    try:
        for name,digest in s['inputs'].items():
            snapshot=root/'executed-inputs'/name
            require(sha(snapshot if snapshot.exists() else PROJECT/name)==digest,'Executed input mismatch: '+name)
        require(len(s['cases'])==464,'Wrong total case count')
        keys=set();baseline_matches=0;repeat_matches=0;points=0;overrides=0;max_gap=0.;max_reference_difference=0.
        for entry in s['cases']:
            folder=root/entry['folder'];case=json.loads((folder/'case.json').read_text());rows=list(csv.DictReader((folder/'trajectory.csv').open()))
            require(len(rows)==len(entry['observations']),'Partial observations missing')
            require(entry['folder'] not in keys,'Duplicate case');keys.add(entry['folder'])
            kind,v=entry['kind'],entry['variant']
            if kind=='scheduled':
                h=case['step'];event=case['event_time'];start=0.;expected_points=round(2/h)+1
                k=int((Decimal(str(event))/Decimal(str(h))).to_integral_value(rounding=ROUND_CEILING))
                switch={'constant':None,'last-before':k-1,'first-at-or-after':k,'next-boundary':k+1}[case['schedule']]
            else:
                event=1.;start=case['start'];expected_points=len(case['endpoints'])+1
                if kind=='linear':
                    require(case['endpoints']==[neighbor(start,case['ulps']),neighbor(start,32),start+.125] and case['inputs']==[1.,-1.,0.],'Wrong linear recipe')
                else:
                    near=neighbor(1.,case['offset']);expected=[.5,.95,near,1.1,1.2] if case['side']=='post' else [.5,near,1.,1.1,1.2]
                    require(case['endpoints']==expected and case['inputs']==[1.,1.]+([-1.25]*3 if case['change'] else [1.]*3),'Wrong neighbor recipe')
            clock=0.;previous=start;count=0;stamp=-1.;snap=0.;event_checks=True
            with localcontext() as ctx:
                ctx.prec=50;x=Decimal('.5');max_error=Decimal(0)
                for i,row in enumerate(rows):
                    if i==0:point=end=start;u=1.
                    elif kind=='scheduled':
                        n=i-1;clock+=h
                        point=n*h if case['clock']=='indexed' else previous if case['clock']=='contiguous' else clock-h
                        end=point+h;u=-1.25 if switch is not None and n>=switch else 1.
                    else:
                        point=previous;end=case['endpoints'][i-1];u=case['inputs'][i-1]
                    require(float(row['point'])==point and float(row['end'])==end and float(row['u'])==u,'Call clock/input mismatch')
                    if i:
                        if kind!='scheduled' or case['clock']=='contiguous':require(point==previous,'Noncontiguous call')
                        max_gap=max(max_gap,abs(point-previous));previous=end
                        duration=D(end)-D(point)
                        if kind=='linear':x+=D(case['slope'])*D(u)*duration
                        else:
                            if count==0 and event<=end:count=1;stamp=max(point,event);snap=u;x=Decimal('-.75');duration=D(end)-D(stamp)
                            eq=D(u)/2;x=eq+(x-eq)*(-2*duration).exp()
                    error=abs(D(row['x'])-x)
                    if kind!='linear':
                        error=max(error,abs(D(row['y'])-x-D(u)/4))
                        event_checks &= int(row['event_count'])==count and abs(float(row['event_stamp'])-stamp)<=1e-14 and float(row['event_input'])==snap
                    max_error=max(max_error,error)
                    original_error=entry['observations'][i]['max_abs_error' if kind=='scheduled' else 'error']
                    max_reference_difference=max(max_reference_difference,abs(float(error)-original_error))
            complete=len(rows)==expected_points
            acceptance=complete and event_checks and max_error<=D(2e-7)
            require(acceptance==(entry['status']=='PASS'),'Independent numerical classification differs')
            if not complete:require('fmi2DoStep failed with status 4' in entry.get('exception','') or entry['exit']=='TIMEOUT','Unexplained incomplete case')
            log=(folder/'worker.log').read_text();init=re.findall(r'TINY_INIT start=(\S+) target=(\S+) step=(\S+)',log);restored=re.findall(r'TINY_RESTORE init=(\S+) solver_flag=(-?\d+)',log)
            require(len(init)==len(restored),'Override not restored')
            for (b,e,hint),(setting,flag) in zip(init,restored):
                b,e,hint=map(float,[b,e,hint]);require(0<hint==e-b<2*math.ulp(1.)*max(abs(b),abs(e)) and float(setting)==0.,'Override outside declared scope')
            if v in ['control','input']:require(not init,'Control had override')
            overrides+=len(init);points+=len(rows)
            if kind=='scheduled' and v in ['control','input'] and case['clock']!='contiguous':
                oldvariant='control' if v=='control' else 'corrected';old=a.baseline/oldvariant/folder.name/'trajectory.csv'
                require((folder/'trajectory.csv').read_bytes()==old.read_bytes(),'PR16 baseline CSV changed');baseline_matches+=1
            if entry['repeat']:
                mainpath=folder.with_name(folder.name.removesuffix('-repeat'))/'trajectory.csv'
                require(mainpath.read_bytes()==(folder/'trajectory.csv').read_bytes(),'Repeat differs');repeat_matches+=1
            report['cases'].append(dict(folder=entry['folder'],kind=kind,variant=v,complete=complete,pass_=acceptance,points=len(rows),max_abs=str(max_error),events_pass=event_checks,overrides=len(init),csv_sha256=sha(folder/'trajectory.csv')))
        require(baseline_matches==80 and repeat_matches==48,'Missing baseline/repeat comparisons')
        for model in ['ScheduledResetCS','TinyIntervalCS']:
            with zipfile.ZipFile(root/model/'export'/(model+'.fmu')) as z:original={n[8:]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')}
            for v in spec['variants']:
                meta=s['builds'][model+'/'+v];tree=Path(meta['sources']);files={str(p.relative_to(tree)):sha(p) for p in tree.rglob('*') if p.is_file()}
                expected=[]
                if v in ['input','combined']:expected.append('fmi-export/fmu2_model_interface.c')
                if v in ['tiny','combined']:expected.append('simulation/solver/cvode_solver.c')
                changed=sorted(n for n in original.keys()|files.keys() if original.get(n)!=files.get(n))
                require(changed==expected and len(original)==len(files)==264,'Unexpected source changes')
                ready=Path(meta['alias']['destination']);require(sha(ready)==meta['alias']['destination_sha256'],'Archive hash mismatch')
                with zipfile.ZipFile(ready) as z:
                    require(z.read('binaries/darwin64/'+model+'.dylib')==z.read('binaries/aarch64-darwin/'+model+'.dylib'),'Binary alias mismatch')
                    for n,digest in files.items():require(hashlib.sha256(z.read('sources/'+n)).hexdigest()==digest,'Source/archive mismatch')
                if v in ['tiny','combined']:
                    code=(tree/'simulation/solver/cvode_solver.c').read_text();require('flag == CV_SUCCESS || flag == CV_TSTOP_RETURN' in code and 'return -1;' in code and 'CVodeSetInitStep(cvodeData->cvode_mem, cvodeData->config.initStepSize)' in code,'Normal solver checks/restoration missing')
                report['source_checks'].append(dict(model=model,variant=v,files=len(files),changed=changed))
        for c in s['commands']:require(sha(root/c['log'])==c['sha256'],'Command log changed')
        require(s['protected_before']==s['protected_after'] and all(sha(Path(p))==h for p,h in s['protected_before'].items()),'Installed files changed')
        candidate=[c for c in report['cases'] if c['variant'] in ['tiny','combined']]
        report.update(status='VERIFIED',candidate_pass=all(c['pass_'] for c in candidate),candidate_cases=len(candidate),candidate_passed=sum(c['pass_'] for c in candidate),points=points,
          baseline_csv_identities=baseline_matches,repeat_full_or_partial_identities=repeat_matches,logged_override_restore_pairs=overrides,max_reference_difference=max_reference_difference,max_call_gap=max_gap,
          protected_files_unchanged=6,counts=s['counts'])
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','source_checks']},indent=2))

if __name__=='__main__':main()
