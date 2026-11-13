#!/usr/bin/env python3
"""Independently verify exporter classifications, analytic trajectories and evidence binding."""
import argparse,csv,hashlib,json,math,subprocess,zipfile
from collections import Counter
from decimal import Decimal,localcontext
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(v,m):
    if not v:raise ValueError(m)
def D(x):return Decimal.from_float(float(x))
def cid(c):return '-'.join(c[k] for k in ['model','route','policy'])+('-repeat' if c.get('repeat') else '')
def native_reference(model,t,n):
    if model=='ScheduledResetCS':
        x=Decimal('.5') if n==0 else Decimal('.5')-Decimal('1.25')*(-2*(t-1)).exp()
        return dict(x=x,y=x+Decimal('.25'),u=Decimal(1),eventStamp=Decimal(-1 if n==0 else 1),eventInput=Decimal(n),eventCount=Decimal(n),**{'der(x)':1-2*x})
    if model=='ContinuousOutput':return dict(y=t)
    captures=['DiscreteInput','LocalInput','ImplicitInput','ParameterCapture','StateInput','OutputStateInput']
    if model=='IntegerCounter':y=Decimal(n)
    elif model in ['DiscreteConstant','OutputStateConstant']:y=Decimal(-1 if n==0 else 2)
    elif model in captures:y=Decimal(0 if n==0 else 1)
    else:y=Decimal(-1) if n==0 else Decimal('.5')+(n-1)
    out=dict(y=y)
    if model in captures and model!='ParameterCapture':out['u']=Decimal(1)
    if model in ['StateInput','OutputStateInput']:out.update(x=Decimal('.5'),**{'der(x)':Decimal(0)})
    if model in ['StateStamp','OutputStateStamp','OutputStateConstant']:out.update(x=Decimal('.5')+t,**{'der(x)':Decimal(1)})
    if model in ['ResetOutputStamp','ResetLocalStamp','ResetStateStamp']:
        out.update(x=Decimal('.5')+t if n==0 else Decimal('-.75')+t-(Decimal('.5')+n-1),**{'der(x)':Decimal(1)})
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh report required')
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),cases=[],workers=[],repeats=[]);counts=Counter();native_points=worker_points=0;worst=Decimal(0)
    phases=[('matrix','research/DISCRETE-OUTPUT-MATRIX.json','19faa8c',root/'run-discrete-output-phase1.py'),('reduction','research/DISCRETE-OUTPUT-REDUCTION-ADDENDUM.json','bcbc068',root/'run-discrete-output-phase2.py'),('state-reduction','research/DISCRETE-OUTPUT-STATE-ADDENDUM.json','2c5ae53',PROJECT/'scripts/run-discrete-output.py')]
    protected=None
    try:
        with localcontext() as ctx:
            ctx.prec=50
            for phase,spec_name,commit,executed in phases:
                base=root/phase;s=json.loads((base/'summary.json').read_text());spec=json.loads((PROJECT/spec_name).read_text());require(s['status']=='COLLECTED_FINDINGS','Incomplete phase')
                frozen=subprocess.check_output(['git','show',commit+':'+spec_name],cwd=PROJECT);require(frozen==(PROJECT/spec_name).read_bytes(),'Frozen spec changed')
                require([x['case'] for x in s['cases']]==spec['cases'] and len(s['cases'])==spec['case_count'],'Case coverage changed')
                for name,h in s['inputs'].items():require(sha(executed if name=='scripts/run-discrete-output.py' else PROJECT/name)==h,'Executed input differs: '+name)
                for c in s['commands']:require(c['exit']==0 and sha(base/c['log'])==c['sha256'],'Command exit/log differs')
                for entry in s['cases']:
                    case=entry['case'];model=case['model'];folder=base/entry['folder'];log=(folder/'compiler.log').read_text();present=entry['artifact_exists']
                    require('completed successfully' in log and 'FLATTEN_BEGIN' in log and 'FLATTEN_END' in log,'Front-end check/flatten absent')
                    require((folder/(model+'.mo')).read_bytes()==(PROJECT/'models/discrete-output'/(model+'.mo')).read_bytes(),'Executed model differs')
                    classification='artifact' if present else 'state_selection_failure' if entry['dynamic_state_selection_failure'] else 'template_failure' if 'Template error' in log else 'nondifferentiable_derivative' if 'not differentiable' in log else 'unclassified_failure'
                    expected='template_failure' if case['policy']=='disable-output-derivatives' else 'nondifferentiable_derivative' if case['policy']=='force-output-derivatives' and model!='ContinuousOutput' else 'state_selection_failure' if case['route']=='cs' and model in ['ScheduledResetCS','ResetOutputStamp'] else 'artifact'
                    require(classification==expected,'Unexpected classification: '+entry['folder']);counts[classification]+=1
                    item=dict(folder=phase+'/'+entry['folder'],classification=classification,process_exit=entry['exit'],artifact_exists=present)
                    if present:
                        artifact=folder/(model+('_res.csv' if case['route']=='native' else '.fmu'));require(sha(artifact)==entry['artifact_sha256'],'Artifact hash differs')
                        if case['route']=='native':
                            data=list(csv.DictReader(artifact.open()));require(data and float(data[0]['time'])==0 and float(data[-1]['time'])==spec['stop'],'Native endpoints missing');max_error=Decimal(0);previous=-1.
                            for row in data:
                                t=D(row['time']);require(float(t)>=previous and all(math.isfinite(float(v)) for v in row.values()),'Native time/nonfinite');previous=float(t)
                                events=[Decimal(1)] if model=='ScheduledResetCS' else [Decimal('.5'),Decimal('1.5')]
                                n=sum(t>=e for e in events);options={n}
                                for k,e in enumerate(events):
                                    if abs(t-e)<=D(spec['event_neighborhood']):options|={k,k+1}
                                errors=[]
                                for n in options:
                                    ref=native_reference(model,t,n);require(set(ref)<=set(row),'Native reference variable missing')
                                    errors.append(max(abs(D(row[k])-v) for k,v in ref.items()))
                                max_error=max(max_error,min(errors))
                            require(max_error<=D(spec['numerical_max_abs']),'Native numerical bound exceeded');native_points+=len(data);worst=max(worst,max_error);item.update(points=len(data),max_abs=str(max_error))
                        else:
                            with zipfile.ZipFile(artifact) as z:require(z.read('modelDescription.xml')==(folder/'generated/modelDescription.xml').read_bytes(),'Metadata archive differs')
                            interfaces=set(entry['metadata']['interfaces']);expected_interfaces={'ModelExchange'} if case['route']=='me' else {'CoSimulation'} if case['route']=='cs' else {'ModelExchange','CoSimulation'};require(interfaces==expected_interfaces,'Wrong interface')
                            vs={v['name']:v for v in entry['metadata']['variables']};y=vs['y'];require(y.get('causality','local')==('local' if model in ['LocalStamp','LocalInput','ResetLocalStamp'] else 'output'),'Wrong y causality')
                            require(y.get('variability','continuous')==('continuous' if model in ['ContinuousOutput','ScheduledResetCS'] else 'discrete'),'Wrong y variability')
                    for name,h in entry['generated'].items():require(sha(folder/name)==h,'Generated evidence differs')
                    report['cases'].append(item)
                    if case['repeat']:
                        other=next(x for x in s['cases'] if x['folder']==entry['folder'].removesuffix('-repeat'));otherlog=(base/other['folder']/'compiler.log').read_text();flatten=lambda t:t.split('FLATTEN_BEGIN',1)[1].split('FLATTEN_END',1)[0]
                        require(other['artifact_exists']==present and flatten(otherlog)==flatten(log),'Repeat classification/flatten differs');same=log.replace(str(folder),'<CASE>')==otherlog.replace(str(base/other['folder']),'<CASE>')
                        report['repeats'].append(dict(folder=phase+'/'+entry['folder'],classification_and_flatten_identical=True,full_normalized_log_identical=same))
                require([x['folder'] for x in s['workers']]==[cid(c) for c in spec['workers']],'Worker coverage differs')
                for entry in s['workers']:
                    folder=base/entry['folder']/'fmpy'
                    if entry['status']=='SKIPPED_MISSING_FMU':require(not (folder.parent/(entry['folder'].split('-')[0]+'.fmu')).exists(),'Skipped existing FMU');report['workers'].append(dict(folder=phase+'/'+entry['folder'],status=entry['status']));continue
                    n,e=verify_worker(entry,folder,spec,root);worker_points+=n;worst=max(worst,e);report['workers'].append(dict(folder=phase+'/'+entry['folder'],status='PASS',points=n,max_abs=str(e)))
                require(s['protected_before']==s['protected_after'] and len(s['protected_before'])==6,'Protected before/after differs')
                if protected is not None:require(protected==s['protected_before'],'Protected files differ between phases')
                protected=s['protected_before']
            follow=json.loads((root/'followup.json').read_text());require(follow['runner_sha256']==sha(PROJECT/'scripts/run-discrete-output.py'),'Follow-up worker source differs')
            require([c['folder'] for c in follow['workers']]==['matrix/DiscreteStamp-cs-default/followup','matrix/ImplicitStamp-cs-default/followup'],'Followup coverage differs')
            for entry in follow['workers']:
                folder=root/entry['folder'];require(sha(folder/'worker.log')==entry['log_sha256'],'Followup log differs');n,e=verify_worker(entry,folder,spec,root);worker_points+=n;worst=max(worst,e);report['workers'].append(dict(folder=entry['folder'],status='PASS',points=n,max_abs=str(e)))
            for path,h in protected.items():require(sha(Path(path))==h,'Protected installation changed')
            report.update(status='VERIFIED_FINDINGS',compiler_cases=len(report['cases']),classifications=dict(counts),native_points=native_points,worker_points=worker_points,max_numerical_abs=str(worst),workers_pass=sum(x['status']=='PASS' for x in report['workers']),workers_skipped=sum(x['status']!='PASS' for x in report['workers']),protected_files_unchanged=6,limits=['Successful artifact creation is not full FMI acceptance.','Three missing-FMU workers remain skipped, not passed.','Native event-neighborhood rows allow either analytic pre/post state; no event-time accuracy claim.','FMPy workers check y only; native CSV verification also checks x/der(x) where present.'])
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','workers','repeats']},indent=2))
def verify_worker(entry,folder,spec,root):
    require(entry['status']=='PASS' and entry['exit']==0,'Worker incomplete');require(sha(folder/'trajectory.csv')==entry['csv_sha256'],'Worker CSV differs')
    data=list(csv.DictReader((folder/'trajectory.csv').open()));require([float(r['end']) for r in data]==spec['worker_endpoints'],'Worker endpoints differ');model=entry['folder'].split('/')[-2] if entry['folder'].endswith('/followup') else entry['folder'];model=model.split('-')[0];previous=0.;max_error=Decimal(0)
    for row in data:
        t=D(row['end']);require(float(row['point'])==previous and (t==0 or previous+(float(t)-previous)==float(t)),'Worker continuity differs');n=sum(t>=x for x in [Decimal('.5'),Decimal('1.5')]);expected=native_reference(model,t,n)['y'];max_error=max(max_error,abs(D(row['y'])-expected));previous=float(t)
    require(max_error<=D(spec['numerical_max_abs']),'Worker numerical bound exceeded')
    alias=entry['alias'];require(sha(Path(alias['source']))==alias['source_sha256'] and sha(Path(alias['destination']))==alias['destination_sha256']==entry['fmu_sha256'],'Worker FMU differs')
    with zipfile.ZipFile(alias['destination']) as z:
        binaries=[n for n in z.namelist() if n.startswith('binaries/') and n.endswith('.dylib')];require(len(binaries)==2,'Binary alias coverage')
        for n in binaries:require(z.read(n)==(folder/'unpacked'/n).read_bytes(),'Worker loaded binary differs')
    if model=='ContinuousOutput':require(len(entry['derivative_observations'])==5 and all(x.get('value')==1. and x['pass_'] for x in entry['derivative_observations']),'Continuous output derivative control differs')
    return len(data),max_error
if __name__=='__main__':main()
