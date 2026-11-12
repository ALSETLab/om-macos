#!/usr/bin/env python3
"""Independent exact-endpoint checks for the bounded elapsed-clock experiment."""
import argparse,csv,hashlib,json,math,re,zipfile
from collections import Counter
from decimal import Decimal,localcontext,ROUND_CEILING
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def D(v):return Decimal.from_float(float(v))
def require(v,m):
    if not v:raise ValueError(m)
def read(p):return list(csv.DictReader(p.open()))
def main():
    p=argparse.ArgumentParser()
    for n in ['root','output']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh verification output required')
    s=json.loads((root/'summary.json').read_text());spec=json.loads((PROJECT/'research/ELAPSED-CLOCK-EXPERIMENT.json').read_text())
    report=dict(status='RUNNING',verifier_sha256=sha(Path(__file__)),cases=[],native=[],sources=[])
    try:
        for n,h in s['inputs'].items():require(sha(PROJECT/n)==h,'Executed input changed: '+n)
        require(sha(Path(s['scheduled_worker']['path']))==s['scheduled_worker']['sha256'],'Scheduled worker changed')
        require(len(s['cases'])==348,'Incomplete trial collection')
        expected_folders=set()
        prior=json.loads((PROJECT/'results/tiny-step-20261110/focused-summary.json').read_text())
        origins=json.loads((PROJECT/'results/time-origin-20261110/summary.json').read_text())
        for variant in ['control','elapsed']:
            for c in prior['cases']:
                if c['variant']=='combined':expected_folders.add('focused/'+variant+'/'+c['kind']+'-'+Path(c['folder']).name)
            for c in origins['cases']:
                if c['variant']=='combined':expected_folders.add('origins/'+variant+'/'+Path(c['folder']).name)
            for origin in spec['physical_time']['origins']:
                for h in spec['physical_time']['steps']:
                    for schedule in spec['physical_time']['schedules']:
                        name=f'physical/{variant}/s{origin}-h{h}-{schedule}';expected_folders.add(name)
                        if h==.01 and schedule=='before-sample':expected_folders.add(name+'-repeat')
        require({c['folder'] for c in s['cases']}==expected_folders and len(expected_folders)==348,'Frozen case coverage differs')
        require({(n['origin'],n['roots']) for n in s['native']}=={(o,r) for o in [0.,1024.] for r in [False,True]},'Native coverage differs')
        counts=Counter();seen=set();ids=repeat_ids=points=logged_steps=0;worst=Decimal(0);candidate_failures=[]
        with localcontext() as ctx:
            ctx.prec=50
            for entry in s['cases']:
                case=entry['case'];folder=root/entry['folder'];data=read(folder/'trajectory.csv');require(entry['folder'] not in seen,'Duplicate trial');seen.add(entry['folder'])
                require(json.loads((folder/'case.json').read_text())==case and sha(folder/'trajectory.csv')==entry['csv_sha256'],'Case/CSV changed')
                scheduled='event_time' in case;kind='scheduled' if scheduled else case['kind'];physical=kind=='physical';linear=kind=='linear'
                start=0. if scheduled else case['start'];expected=round(2/case['step'])+1 if scheduled else len(case['endpoints'])+1
                event=case['event_time'] if scheduled else start+.0625 if physical else 1.
                if scheduled:
                    h=case['step'];k=int((Decimal(str(event))/Decimal(str(h))).to_integral_value(rounding=ROUND_CEILING));switch={'constant':None,'last-before':k-1,'first-at-or-after':k,'next-boundary':k+1}[case['schedule']]
                previous=start;accum=0.;x=Decimal('.5');count=0;stamp=-1.;snap=0.;max_error=Decimal(0);events_ok=True
                for i,row in enumerate(data):
                    if not i:point=end=start;u=1.
                    elif scheduled:
                        accum+=h;n=i-1;point=n*h if case['clock']=='indexed' else previous if case['clock']=='contiguous' else accum-h;end=point+h;u=-1.25 if switch is not None and n>=switch else 1.
                    else:point=previous;end=case['endpoints'][i-1];u=case['inputs'][i-1]
                    require(all(math.isfinite(float(v)) for v in row.values()),'Nonfinite observation')
                    require([float(row[n]) for n in ['point','end','u']]==[point,end,u],'Clock/input differs')
                    if i:
                        if not scheduled or case['clock']=='contiguous':require(point==previous and point+(end-point)==end,'Noncontiguous calls')
                        begin=point
                        if not linear and not count and event<=end:x=Decimal('-.75');begin=max(point,event);count=1;stamp=begin;snap=u
                        duration=D(end)-D(begin)
                        if linear:x+=D(case['slope'])*D(u)*duration
                        elif physical:
                            first=(D(u)+D(begin)-D(start))/2-Decimal('.25');last=(D(u)+D(end)-D(start))/2-Decimal('.25');x=last+(x-first)*(-2*duration).exp()
                        else:eq=D(u)/2;x=eq+(x-eq)*(-2*duration).exp()
                    error=abs(D(row['x'])-x)
                    if not linear:
                        error=max(error,abs(D(row['y'])-x-D(u)/4));events_ok&=int(row['event_count'])==count and abs(float(row['event_stamp'])-stamp)<=1e-14 and float(row['event_input'])==snap
                    if physical:events_ok&=float(row['physicalTime'])==end
                    max_error=max(max_error,error);previous=end
                complete=len(data)==expected;passed=complete and events_ok and max_error<=D(2e-7)
                require(passed==(entry['status']=='PASS'),'Independent classification differs: '+entry['folder'])
                require(entry['exit']==(0 if passed else 1),'Unexpected worker exit')
                if entry['variant']=='elapsed' and not passed:candidate_failures.append(entry['folder'])
                if entry['variant']=='elapsed':worst=max(worst,max_error)
                if 'reference_csv' in entry:
                    old=Path(entry['reference_csv']);require(sha(old)==entry['reference_sha256'],'Reference CSV changed')
                    if entry['variant']=='control':require(old.read_bytes()==(folder/'trajectory.csv').read_bytes(),'Original control changed');ids+=1
                if entry['repeat']:
                    old=folder.with_name(folder.name.removesuffix('-repeat'))/'trajectory.csv';require(old.read_bytes()==(folder/'trajectory.csv').read_bytes(),'Repeat mismatch');repeat_ids+=1
                log=(folder/'worker.log').read_text()
                markers=re.findall(r'EPOCH_STEP origin=(\S+) target=(\S+) returned=(\S+) physical=(\S+)',log)
                for origin,target,returned,physical_time in markers:
                    origin,target,returned,physical_time=map(float,[origin,target,returned,physical_time]);require(returned==target and physical_time==origin+returned,'Clock mapping in solver return differs')
                if entry['variant']=='control':require(not markers,'Control has elapsed clock')
                logged_steps+=len(markers);points+=len(data);counts[f"{entry['group']}/{entry['variant']}/{'pass' if passed else 'fail'}"]+=1
                report['cases'].append(dict(folder=entry['folder'],complete=complete,pass_=passed,events_pass=events_ok,max_abs=str(max_error),points=len(data),csv_sha256=sha(folder/'trajectory.csv')))
            require(ids==160 and repeat_ids==44,'Missing baseline/repeat comparisons')
            native_pass=True
            for entry in s['native']:
                data=read(root/entry['csv']);require(sha(root/entry['csv'])==entry['csv_sha256'],'Native CSV changed')
                complete=entry['exit']==0 and len(data)==(3 if entry['roots'] else 2)
                if not complete:
                    require(entry['exit']==2 and len(data)==1 and entry['roots'] and 'CVODE flag=-22' in (root/entry['csv']).with_suffix('.log').read_text(),'Unexplained native failure')
                start=D(entry['origin']);x=Decimal('.5');previous=start;maximum=Decimal(0)
                for i,row in enumerate(data):
                    end=D(row['physical']);u=Decimal(1) if row['phase']=='0' else Decimal(-1)
                    x+=(1+u)*(end-previous)+(end*end-previous*previous)/2048;maximum=max(maximum,abs(D(row['state'])-x));previous=end
                    if entry['roots'] and not i:require(int(row['flag'])==2 and abs(end-start-Decimal('.03125'))<Decimal('1e-10') and int(row['root_calls'])>0,'Native physical root mismatch')
                    else:require(int(row['flag'])==1 and end==start+(Decimal('.0625') if row['phase']=='0' else Decimal('.125')),'Native stop mismatch')
                    require(int(row['rhs_calls'])>0,'No physical RHS evaluation')
                passed=complete and maximum<=D(2e-7);native_pass&=passed;report['native'].append(dict(csv=entry['csv'],max_abs=str(maximum),pass_=passed,complete=complete,exit=entry['exit'],roots=entry['roots'],origin=entry['origin']))
            require(len(s['native'])==4,'Missing native coverage')
            for name,meta in s['builds'].items():
                original=Path(meta['source']);require(sha(original)==meta['source_sha256'],'Original source FMU changed')
                with zipfile.ZipFile(original) as z:old={n:z.read(n) for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')}
                alias=meta['alias'];ready=Path(alias['destination']);require(sha(ready)==alias['destination_sha256'],'Candidate FMU changed')
                with zipfile.ZipFile(ready) as z:
                    new={n:z.read(n) for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')}
                    model=name.split('/')[0];require(z.read('binaries/darwin64/'+model+'.dylib')==z.read('binaries/aarch64-darwin/'+model+'.dylib'),'ARM64 alias differs')
                changed=sorted(n for n in old.keys()|new.keys() if old.get(n)!=new.get(n));wanted=['sources/simulation/solver/cvode_solver.c']
                if name!='PhysicalClockCS/control':wanted.append('sources/simulation/solver/cvode_solver.h')
                if name.startswith('PhysicalClockCS/'):wanted.insert(0,'sources/fmi-export/fmu2_model_interface.c')
                require(changed==wanted and len(new)==len(old)==264,'Unexpected source changes')
                tree=Path(alias['source']).parent/('runtime-PhysicalClockCS/unpacked/sources' if name.startswith('PhysicalClockCS/') else 'unpacked/sources')
                if name.startswith('PhysicalClockCS/'):tree=Path(alias['source']).parent/'unpacked/sources'
                require(all((tree/n[8:]).read_bytes()==b for n,b in new.items()),'Build-tree/archive mismatch')
                report['sources'].append(dict(model=name,files=264,changed=changed,source_archive_exact=True))
            for c in s['commands']:require(sha(root/c['log'])==c['sha256'],'Command log changed')
            for p,h in s['native_libraries'].items():require(sha(Path(p))==h,'Solver archive changed')
            require(len(s['protected_before'])==6 and s['protected_before']==s['protected_after'] and all(sha(Path(p))==h for p,h in s['protected_before'].items()),'Protected files changed')
            report.update(status='VERIFIED',candidate_pass=not candidate_failures and native_pass,fmu_candidate_pass=not candidate_failures,candidate_failures=candidate_failures,counts=dict(counts),points=points,candidate_max_abs=str(worst),control_csv_identities=ids,repeat_csv_identities=repeat_ids,logged_elapsed_steps=logged_steps,protected_files_unchanged=6,summary_sha256=sha(root/'summary.json'))
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','sources']},indent=2))
if __name__=='__main__':main()
