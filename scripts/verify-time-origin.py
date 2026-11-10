#!/usr/bin/env python3
"""Audit the time-origin diagnosis without importing the numerical runner."""
import argparse,csv,hashlib,itertools,json,math,subprocess,tempfile,zipfile
from collections import Counter
from decimal import Decimal,localcontext
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
FIELDS='phase returned target tn last_step next_step steps order state internal_state derivative estimated_error weight flag'.split()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def D(x):return Decimal.from_float(float(x))
def require(v,m):
    if not v:raise ValueError(m)
def rows(p):return list(csv.DictReader(p.open()))
def key(c):return c['start'],c['slope'],c['ulps'],c['schedule']
def case_name(c):return f"s{c['start']}-d{c['slope']}-n{c['ulps']}-{c['schedule']}"
def audit_numeric(case,data):
    start=case['start'];previous=start;x=Decimal('.5');worst=Decimal(0)
    for i,row in enumerate(data):
        point=previous;end=start if i==0 else case['endpoints'][i-1];u=1. if i==0 else case['inputs'][i-1]
        require(all(math.isfinite(float(v)) for v in row.values()),'Nonfinite CSV')
        require([float(row[k]) for k in ['point','end','u']]==[point,end,u],'Clock/input mismatch')
        if i:
            require(end>point and point+(end-point)==end,'Noncontiguous/unrepresentable endpoint')
            x+=D(case['slope'])*D(u)*(D(end)-D(point))
        worst=max(worst,abs(D(row['x'])-x));previous=end
    return worst,len(data)==len(case['endpoints'])+1

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['root','baseline','output']:parser.add_argument('--'+name,type=Path,required=True)
    a=parser.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh report required')
    s=json.loads((root/'summary.json').read_text());prior=json.loads((a.baseline/'summary.json').read_text())
    spec=json.loads((PROJECT/'research/TIME-ORIGIN-DIAGNOSIS.json').read_text())
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),cases=[],trace_sources=[],mechanism=[],native=[])
    try:
        require(s['status']=='DIAGNOSIS_COLLECTED','Incomplete runner')
        require(spec['acceptance_max_abs']==2e-7 and spec['decimal_precision']==50,'Changed acceptance')
        for n,h in s['inputs'].items():require(sha(PROJECT/n)==h,'Executed source differs: '+n)
        expected=set()
        for v,o,d in itertools.product(spec['variants'],spec['origins'],spec['slopes']):
            for n,schedule in [(n,z) for n,z in itertools.product(spec['first_ulps'],['replay','constant_split'])]+[(32,'constant_single')]:
                expected.add((v,o,d,n,schedule,False))
                if v=='combined' and o==1024. and schedule=='replay':expected.add((v,o,d,n,schedule,True))
        seen=set();counts=Counter();origins=Counter();base_ids=repeat_ids=points=0
        with localcontext() as ctx:
            ctx.prec=50
            for entry in s['cases']:
                case=entry['case'];folder=root/entry['folder'];data=rows(folder/'trajectory.csv')
                require(json.loads((folder/'case.json').read_text())==case,'Case metadata differs')
                ident=(entry['variant'],*key(case),entry['repeat']);require(ident not in seen,'Duplicate case');seen.add(ident)
                q=Decimal(2)**-42;o=D(case['start']);n=case['ulps'];schedule=case['schedule']
                deltas=[32*q] if schedule=='constant_single' else [n*q,32*q]
                if schedule=='replay':deltas.append(Decimal('.125'))
                require([D(e)-o for e in case['endpoints']]==deltas,'Elapsed durations not matched')
                require(case['inputs']==([1.,-1.,0.] if schedule=='replay' else [1.]*len(deltas)),'Wrong inputs')
                require(sha(folder/'trajectory.csv')==entry['csv_sha256'],'CSV hash mismatch')
                require(len(data)==len(entry['observations']),'Observation count differs')
                error,complete=audit_numeric(case,data);passed=complete and error<=D(2e-7)
                require(passed==(entry['status']=='PASS'),'Numerical classification differs')
                require(entry['exit']==(0 if passed else 1),'Unexpected worker exit')
                if not complete:
                    require('fmi2DoStep failed with status 4' in entry.get('exception',''),'Unexplained partial output')
                    require('##CVODE## -27' in (folder/'worker.log').read_text(),'Unexpected fatal cause')
                classification='pass' if passed else 'numerical_failure' if complete else 'fatal'
                if not entry['repeat']:
                    counts[f"{entry['variant']}/{case['start']}/{schedule}/{classification}"]+=1
                    origins[f"{case['start']}/{classification}"]+=1
                if entry['repeat']:
                    require((folder.with_name(folder.name.removesuffix('-repeat'))/'trajectory.csv').read_bytes()==(folder/'trajectory.csv').read_bytes(),'Repeat differs');repeat_ids+=1
                if case['start']==1024. and schedule=='replay' and not entry['repeat']:
                    matches=[c for c in prior['cases'] if c['variant']==entry['variant'] and c['case'].get('kind')=='linear' and not c['repeat'] and all(c['case'][k]==case[k] for k in ['start','slope','ulps','endpoints','inputs'])]
                    require(len(matches)==1,'Missing original replay');old=a.baseline/matches[0]['folder']/'trajectory.csv'
                    require(old.read_bytes()==(folder/'trajectory.csv').read_bytes(),'PR17 replay changed');base_ids+=1
                points+=len(data)
                report['cases'].append(dict(folder=entry['folder'],classification=classification,complete=complete,points=len(data),max_abs=str(error),csv_sha256=sha(folder/'trajectory.csv')))
            require(seen==expected and len(seen)==80,'Wrong matrix coverage')
            require(base_ids==16 and repeat_ids==8,'Missing identity checks')
            originals={}
            for v,meta in s['source_fmus'].items():
                require(meta['sha256']==prior['builds']['TinyIntervalCS/'+v]['alias']['destination_sha256']==sha(Path(meta['path'])),'PR17 FMU changed')
                with zipfile.ZipFile(meta['path']) as z:originals[v]={n:z.read(n) for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')}
            for v,meta in s['builds'].items():
                tree=root/v/'unpacked';new={'sources/'+str(p.relative_to(tree/'sources')):p.read_bytes() for p in (tree/'sources').rglob('*') if p.is_file()}
                changed=sorted(n for n in originals['combined'].keys()|new.keys() if originals['combined'].get(n)!=new.get(n))
                require(changed==['sources/simulation/solver/cvode_solver.c'] and len(new)==264,'Unexpected trace source change')
                name=changed[0];code=tree/name;patch=root/v/'trace.patch'
                require(digest(originals['combined'][name])==meta['source_before_sha256'] and sha(code)==meta['source_after_sha256'] and sha(patch)==meta['patch_sha256'],'Source hashes differ')
                with tempfile.TemporaryDirectory(prefix='time-origin-patch-') as tmp:
                    restored=Path(tmp)/'restored.c'
                    result=subprocess.run(['/usr/bin/patch','--batch','--reverse','--output',str(restored),str(code),str(patch)],capture_output=True,text=True)
                    require(result.returncode==0 and restored.read_bytes()==originals['combined'][name],'Trace patch does not reverse exactly')
                for k in ['source','destination']:require(sha(Path(meta['alias'][k]))==meta['alias'][k+'_sha256'],'Trace archive changed')
                with zipfile.ZipFile(meta['alias']['destination']) as z:
                    for n,b in new.items():require(z.read(n)==b,'Source/archive mismatch')
                    require(z.read('binaries/darwin64/TinyIntervalCS.dylib')==z.read('binaries/aarch64-darwin/TinyIntervalCS.dylib'),'Alias differs')
                report['trace_sources'].append(dict(variant=v,files=264,changed=changed,reverse_patch_exact=True,source_archive_exact=True,binary_alias_exact=True))
            trace_keys=set();trace_ids=0
            for entry in s['traces']:
                folder=root/entry['folder'];case=entry['case'];name=case_name(case);trace_keys.add((entry['variant'],*key(case)))
                require((folder/'trajectory.csv').read_bytes()==(root/'matrix/combined'/name/'trajectory.csv').read_bytes(),'Trace changed trajectory');trace_ids+=1
                parsed=[]
                for line in (folder/'worker.log').read_text().splitlines():
                    if line.startswith('TIME_TRACE,'):
                        cells=line.split(',')[1:];require(len(cells)==len(FIELDS),'Wrong trace layout')
                        parsed.append({k:v if k=='phase' else float(v) for k,v in zip(FIELDS,cells)})
                require(parsed==entry['trace'] and all(math.isfinite(v) for r in parsed for k,v in r.items() if k!='phase'),'Trace metadata mismatch')
                before=[r for r in parsed if r['phase']=='before'];after=[r for r in parsed if r['phase']=='after']
                require(len(before)==len(after)==len(case['endpoints']),'Missing trace pairs')
                if entry['variant']=='internal':require(any(r['phase']=='internal' for r in parsed),'Missing internal steps')
                else:require(not any(r['phase']=='internal' for r in parsed),'Boundary instrumentation differs')
                for i,(b,e) in enumerate(zip(before,after)):
                    require(e['target']==e['returned']==case['endpoints'][i] and b['target']==e['target'],'Returned endpoint differs')
                    data=rows(folder/'trajectory.csv')
                    require(b['returned']==float(data[i+1]['point']) and b['state']==float(data[i]['x']) and e['state']==float(data[i+1]['x']),'Trace and CSV state/time differ')
                    if b['steps']==0 and e['steps']==1:
                        rate=D(case['slope'])*D(case['inputs'][i]);h=D(e['last_step']);advance=D(e['tn'])-D(b['tn'])
                        observed=D(e['state'])-D(b['state'])-rate*(D(e['target'])-D(b['tn']))
                        predicted=rate*(h-advance)
                        internal_residual=D(e['internal_state'])-D(b['state'])-rate*h
                        dense_residual=D(e['state'])-D(e['internal_state'])-D(e['derivative'])*(D(e['target'])-D(e['tn']))
                        # This is a rounding residual check, not the trajectory acceptance bound.
                        require(max(abs(observed-predicted),abs(internal_residual),abs(dense_residual))<Decimal('1e-12'),'One-step mechanism does not explain trace')
                        report['mechanism'].append(dict(folder=entry['folder'],call=i+1,rate=str(rate),integrated_step=str(h),represented_advance=str(advance),clock_mismatch=str(h-advance),observed_local_state_error=str(observed),predicted_local_state_error=str(predicted),explanation_residual=str(observed-predicted),internal_residual=str(internal_residual),dense_residual=str(dense_residual),weighted_local_error=str(abs(D(e['estimated_error'])*D(e['weight']))),dense_extrapolation_steps=str((D(e['target'])-D(e['tn']))/h),order=e['order'],flag=e['flag']))
            selections={(o,1e12,n,schedule) for o in spec['origins'] for n,schedule in [(32,'constant_single'),(4,'replay'),(8,'replay')]}
            require(trace_keys=={(v,*k) for v in ['boundary','internal'] for k in selections} and trace_ids==12,'Trace coverage differs')
            native_keys=set();native_worst=Decimal(0)
            for entry in s['native']:
                case=entry['case'];folder=root/entry['folder'];data=rows(folder/'trajectory.csv');native_keys.add(key(case))
                require(entry['exit']==0 and sha(folder/'trajectory.csv')==entry['csv_sha256'],'Native run failed/changed')
                error,complete=audit_numeric(case,data);require(complete,'Native partial output')
                reference=rows(root/'matrix/combined'/case_name(case)/'trajectory.csv');difference=max(abs(D(a['x'])-D(b['x'])) for a,b in zip(data,reference))
                require(difference<=Decimal('1e-14'),'Native/FMU results differ');native_worst=max(native_worst,difference)
                report['native'].append(dict(folder=entry['folder'],max_abs=str(error),pass_=error<=D(2e-7),fmu_max_difference=str(difference),csv_sha256=sha(folder/'trajectory.csv')))
            require(native_keys==selections and len(s['native'])==6,'Native coverage differs')
            linkage=(root/'native/linkage.log').read_text().splitlines()[1:]
            require(len(linkage)==1 and '/usr/lib/libSystem.B.dylib ' in linkage[0],'Unexpected native dynamic dependency')
            for p,h in s['native_libraries'].items():require(sha(Path(p))==h,'Native library changed')
            for c in s['commands']:require(sha(root/c['log'])==c['sha256'],'Command log changed')
            protected=s['protected_before'];require(len(protected)==6 and protected==s['protected_after'] and all(sha(Path(p))==h for p,h in protected.items()),'Protected installation changed')
            report.update(status='VERIFIED_DIAGNOSIS',numerical_suite_accepted=False,main_counts=dict(sorted(counts.items())),origin_counts=dict(sorted(origins.items())),points=points,original_replay_csv_identities=base_ids,repeat_csv_identities=repeat_ids,trace_csv_identities=trace_ids,native_fmu_max_difference=str(native_worst),native_dynamic_dependencies=['/usr/lib/libSystem.B.dylib'],protected_files_unchanged=6,command_log_hashes=len(s['commands']),summary_sha256=sha(root/'summary.json'))
    except Exception as error:report.update(status='FAIL',exception=repr(error));raise
    finally:a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','mechanism','trace_sources','main_counts','native']},indent=2))

if __name__=='__main__':main()
