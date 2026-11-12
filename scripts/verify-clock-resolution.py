#!/usr/bin/env python3
"""Independently classify frozen root/aging probes at 50-digit precision."""
import argparse,csv,hashlib,itertools,json,math,re
from collections import Counter
from decimal import Decimal,localcontext
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def D(x):return Decimal.from_float(float(x))
def require(v,m):
    if not v:raise ValueError(m)
def rows(p):return list(csv.DictReader(p.open()))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ['root','output']:parser.add_argument('--'+n,type=Path,required=True)
    a=parser.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh verification report required');s=json.loads((root/'summary.json').read_text());spec=json.loads((PROJECT/'research/CLOCK-RESOLUTION-MATRIX.json').read_text())
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),native=[],aging=[])
    try:
        require(s['status']=='COLLECTED_BOUNDARIES','Incomplete collection')
        for n,h in s['inputs'].items():require(sha(PROJECT/n)==h,'Executed input changed: '+n)
        ns=spec['native_roots'];fs=spec['fmi_aging'];native_keys=set();aging_keys=set();native_counts=Counter();aging_counts=Counter();root_ids=aging_ids=0;points=0;root_worst=Decimal(0);state_worst=Decimal(0);age_worst=Decimal(0);zero_tails=subulp_tails=marker_count=0
        with localcontext() as ctx:
            ctx.prec=50
            for entry in s['native']:
                folder=root/entry['folder'];case=entry['case'];require(json.loads((folder/'case.json').read_text())==case and sha(folder/'trajectory.csv')==entry['csv_sha256'],'Native metadata/CSV changed')
                key=(case['origin'],case['clock'],case['kind'],case['offset'],entry['repeat']);require(key not in native_keys,'Duplicate native case');native_keys.add(key)
                require(case['represented_target']==case['origin']+case['offset'] and case['stop']==case['origin']+.125,'Target recipe differs')
                data=rows(folder/'trajectory.csv');require(data and all(math.isfinite(float(v)) for row in data for v in row.values()),'Empty/nonfinite native trajectory')
                successful=[r for r in data if int(r['flag'])>=0];roots=[r for r in data if int(r['flag'])==2];fatal=[r for r in data if int(r['flag'])<0]
                max_state=max((abs(D(r['x'])-(Decimal('.5')+D(r['physical'])-D(case['origin']))) for r in successful),default=Decimal(0))
                max_root=max((abs(D(r['physical'])-D(case['represented_target'])) for r in roots),default=Decimal(0))
                local_error=max((abs((D(r['returned']) if case['clock']=='elapsed' else D(r['returned'])-D(case['origin']))-(D(case['represented_target'])-D(case['origin']))) for r in roots),default=Decimal(0))
                complete=entry['exit']==0 and not fatal and int(data[-1]['flag']) in [0,1] and float(data[-1]['physical'])==case['stop']
                if not complete:require(entry['exit']==2 and fatal and int(fatal[-1]['flag'])==-22 and 'SOLVER_ERROR,-22' in (folder/'worker.log').read_text(),'Unexplained native failure')
                for row in data:
                    returned=float(row['returned']);physical=case['origin']+returned if case['clock']=='elapsed' else returned
                    require(float(row['physical'])==physical,'Clock mapping differs')
                accepted=complete and len(roots)==1 and max_state<=D(2e-7) and max_root<=D(1e-10)
                classification='fatal' if not complete else 'root_count_failure' if len(roots)!=1 else 'state_accuracy_failure' if max_state>D(2e-7) else 'root_accuracy_failure' if max_root>D(1e-10) else 'pass'
                trace=[]
                for line in (folder/'worker.log').read_text().splitlines():
                    if line.startswith('ROOT_EVAL,'):
                        t,physical,x,g=map(float,line.split(',')[1:]);expected_physical=case['origin']+t if case['clock']=='elapsed' else t;require(physical==expected_physical,'Callback mapping differs')
                        gt=physical-case['represented_target'];gs=x-(.5+(case['represented_target']-case['origin']));expected_g=gt if case['kind']=='time' else gs if case['kind']=='state' else gt+gs;require(g==expected_g,'Callback root equation differs')
                        trace.append(dict(solver_time=t,physical=physical,x=x,g=g))
                require(len(trace)==int(data[-1]['root_calls']),'Missing callback trace')
                plateaus=[dict(first=a,second=b) for a,b in zip(trace,trace[1:]) if a['solver_time']!=b['solver_time'] and a['physical']==b['physical'] and a['g']==b['g']==0.]
                if not entry['repeat']:native_counts[case['clock']+'/'+case['kind']+'/'+classification]+=1
                if entry['repeat']:
                    require((folder.with_name(folder.name.removesuffix('-repeat'))/'trajectory.csv').read_bytes()==(folder/'trajectory.csv').read_bytes(),'Native repeat differs');root_ids+=1
                state_worst=max(state_worst,max_state);root_worst=max(root_worst,max_root)
                report['native'].append(dict(folder=entry['folder'],classification=classification,pass_=accepted,complete=complete,root_count=len(roots),max_state_abs=str(max_state),max_physical_root_abs=str(max_root),max_solver_elapsed_root_abs=str(local_error),represented_offset_error=str(D(case['represented_target'])-D(case['origin'])-D(case['offset'])),physical_ulp=math.ulp(case['represented_target']),plateau_pairs=plateaus,successful_rows=len(successful),failed_call_rows=len(fatal),csv_sha256=entry['csv_sha256']))
            for entry in s['aging']:
                folder=root/entry['folder'];case=entry['case'];key=(entry['variant'],case['origin'],case['age'],case['slope'],case['warmup_calls'],entry['repeat']);require(key not in aging_keys,'Duplicate aging case');aging_keys.add(key)
                require(json.loads((folder/'case.json').read_text())==case and sha(folder/'trajectory.csv')==entry['csv_sha256'],'Aging metadata/CSV changed')
                require(entry['fmu_sha256']==s['fmus'][entry['variant']]['destination_sha256'],'Wrong FMU worker')
                origin=case['origin'];warm=origin+case['age'];q=math.ulp(warm);n=case['warmup_calls'];ends=[origin+case['age']*i/n for i in range(1,n+1)]+[warm+i*q for i in fs['tail_ulps']]+[warm+.125]
                data=rows(folder/'trajectory.csv');require(entry['endpoints']==ends and len(data)==len(ends)+1,'Aging endpoint coverage differs')
                previous=origin;previous_x=None;max_error=max_floor=max_increment=Decimal(0);tail=[]
                for i,(row,end) in enumerate(zip(data,[origin]+ends)):
                    require(all(math.isfinite(float(row[k])) for k in ['point','end','x']),'Nonfinite aging value');require(float(row['point'])==previous and float(row['end'])==end,'Aging time/input mismatch')
                    if i:require(end>previous and previous+(end-previous)==end,'Noncontiguous aging call')
                    exact=Decimal('.5')+D(case['slope'])*(D(end)-D(origin));error=abs(D(row['x'])-exact);floor=abs(D(float(exact))-exact);max_error=max(max_error,error);max_floor=max(max_floor,floor)
                    expected_phase='initial' if i==0 else 'warmup' if i<=n else 'tail';require(row['phase']==expected_phase,'Phase mismatch')
                    if i>n:
                        exact_increment=D(case['slope'])*(D(end)-D(previous));observed_increment=D(row['x'])-previous_x;increment_error=abs(observed_increment-exact_increment);max_increment=max(max_increment,increment_error)
                        subulp=abs(exact_increment)<D(math.ulp(float(previous_x)));zero=observed_increment==0 and exact_increment!=0;subulp_tails+=subulp;zero_tails+=zero
                        tail.append(dict(point=previous,end=end,exact_increment=str(exact_increment),observed_increment=str(observed_increment),increment_error=str(increment_error),below_previous_state_ulp=subulp,nonzero_exact_but_zero_observed=zero))
                    previous=end;previous_x=D(row['x'])
                passed=max_error<=D(2e-7);require(passed==(entry['status']=='PASS') and entry['exit']==(0 if passed else 1),'Aging classification differs')
                markers=re.findall(r'EPOCH_STEP origin=(\S+) target=(\S+) returned=(\S+) physical=(\S+)',(folder/'worker.log').read_text())
                if entry['variant']=='elapsed':
                    require(len(markers)==len(ends),'Missing elapsed-step records')
                    for fields,end in zip(markers,ends):
                        epoch,target,returned,physical=map(float,fields);require(epoch==origin and target==end-origin and returned==target and physical==end,'Epoch changed or return differs')
                else:require(not markers,'Control unexpectedly rebases clock')
                require(re.findall(r'CVODE uses internal root finding method (YES|NO)',(folder/'worker.log').read_text())==['NO'],'FMI roots unexpectedly enabled')
                marker_count+=len(markers);age_worst=max(age_worst,max_error);points+=len(data)
                if not entry['repeat']:aging_counts[entry['variant']+'/'+('pass' if passed else 'fail')]+=1
                if entry['repeat']:
                    require((folder.with_name(folder.name.removesuffix('-repeat'))/'trajectory.csv').read_bytes()==(folder/'trajectory.csv').read_bytes(),'Aging repeat differs');aging_ids+=1
                report['aging'].append(dict(folder=entry['folder'],pass_=passed,points=len(data),max_abs=str(max_error),max_nearest_binary64_reference_error=str(max_floor),max_tail_increment_error=str(max_increment),tail=tail,epoch_preserved=entry['variant']=='elapsed',csv_sha256=entry['csv_sha256']))
            expected_native={(o,c,k,d,False) for o,c,k,d in itertools.product(ns['origins'],ns['clock_modes'],ns['root_kinds'],ns['offsets'])}|{(1024.,'elapsed','time',d,True) for d in ns['offsets']}
            expected_aging={(v,o,t,r,n,False) for v,o,t,r,n in itertools.product(fs['variants'],fs['origins'],fs['ages'],fs['slopes'],fs['warmup_calls'])}|{(v,1024.,1048576.,1e-6,128,True) for v in fs['variants']}
            require(native_keys==expected_native and len(native_keys)==50 and aging_keys==expected_aging and len(aging_keys)==74,'Frozen coverage differs')
            require(root_ids==aging_ids==2,'Missing repeats')
            for v,meta in s['fmus'].items():require(sha(Path(meta['destination']))==meta['destination_sha256'],'Reused FMU changed')
            for p,h in s['native_libraries'].items():require(sha(Path(p))==h,'Native library changed')
            require(sha(root/'native/probe')==s['native_binary_sha256'],'Native binary changed')
            linkage=(root/'native/linkage.log').read_text().splitlines()[1:];require(len(linkage)==1 and '/usr/lib/libSystem.B.dylib' in linkage[0],'Unexpected native dynamic dependency')
            for c in s['commands']:require(sha(root/c['log'])==c['sha256'],'Command log changed')
            require(len(s['protected_before'])==6 and s['protected_before']==s['protected_after'] and all(sha(Path(p))==h for p,h in s['protected_before'].items()),'Protected installation changed')
            report.update(status='VERIFIED_BOUNDARIES',prior_root_gate_unchanged=True,native_main_counts=dict(sorted(native_counts.items())),aging_main_counts=dict(aging_counts),aging_points=points,max_aging_abs=str(age_worst),max_native_state_abs=str(state_worst),max_native_physical_root_abs=str(root_worst),native_repeat_identities=root_ids,aging_repeat_identities=aging_ids,logged_unchanged_epoch_steps=marker_count,tail_increments_below_state_ulp=subulp_tails,nonzero_exact_zero_observed_tail_increments=zero_tails,protected_files_unchanged=6,summary_sha256=sha(root/'summary.json'))
    except Exception as error:report.update(status='FAIL',exception=repr(error));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['native','aging']},indent=2))
if __name__=='__main__':main()
