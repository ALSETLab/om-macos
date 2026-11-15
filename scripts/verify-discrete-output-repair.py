#!/usr/bin/env python3
"""Check the frozen paired compiler gate and analytic output/derivative references."""
import argparse,csv,hashlib,json,math,re,runpy,subprocess,zipfile
from decimal import Decimal,localcontext
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(v,m):
    if not v:raise ValueError(m)
def D(x):return Decimal.from_float(float(x))
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh report required')
    base=root/'tests';buildroot=root/'compiler';s=json.loads((base/'summary.json').read_text());b=json.loads((buildroot/'summary.json').read_text());spec=json.loads((PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_text());ref=runpy.run_path(str(PROJECT/'scripts/verify-discrete-output.py'))['native_reference']
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),reference_script_sha256=sha(PROJECT/'scripts/verify-discrete-output.py'),cases=[],workers=[]);native_points=worker_points=derivative_points=mapping_checks=0;worst=Decimal(0);dworst=Decimal(0)
    try:
        require(s['status']=='COLLECTED_REPAIR' and b['status']=='BUILT_PAIRED_MODULES','Incomplete collection/build');require(sha(buildroot/'summary.json')==s['build_summary_sha256'],'Build report changed');require(b['script_sha256']==sha(PROJECT/'scripts/build-discrete-output-candidate.py'),'Build recipe changed')
        frozen=subprocess.check_output(['git','show','ee8fe79:research/DISCRETE-OUTPUT-REPAIR.json'],cwd=PROJECT);require(frozen==(PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_bytes(),'Frozen spec changed')
        for name,h in s['inputs'].items():require(sha(PROJECT/name)==h,'Input changed: '+name)
        for folder,data in [(base,s),(buildroot,b)]:
            for c in data['commands']:require(c['exit']==0 and sha(folder/c['log'])==c['sha256'],'Command/log changed')
        expected={(v,m,r,False) for v in spec['variants'] for m in spec['models'] for r in spec['routes']}|{(v,spec['repeat_model'],'cs',True) for v in spec['variants']};seen=set()
        with localcontext() as ctx:
            ctx.prec=50
            for entry in s['cases']:
                c=entry['case'];variant=entry['variant'];model=c['model'];folder=base/entry['folder'];key=(variant,model,c['route'],c['repeat']);require(key not in seen,'Duplicate case');seen.add(key)
                require((folder/(model+'.mo')).read_bytes()==(PROJECT/'models/discrete-output'/(model+'.mo')).read_bytes(),'Model changed');log=(folder/'compiler.log').read_text();prefix=Path(b['variants'][variant]['prefix']);expectedlib=str(prefix/'lib/omc/libOpenModelicaCompiler.dylib');loaded=set(re.findall(r'^dyld\[\d+\]: <[^>]+> (.*libOpenModelicaCompiler\.dylib)$',log,re.M));require(loaded=={expectedlib} and entry['compiler_loaded'],'Wrong compiler loaded')
                negative=variant=='control' and c['route']=='cs' and model in ['ResetOutputStamp','ScheduledResetCS'];require(entry['artifact_exists']!=negative and entry['state_selection_failure']==negative,'Unexpected compiler outcome: '+entry['folder']);item=dict(folder=entry['folder'],classification='preserved_control_failure' if negative else 'artifact')
                if negative:
                    require('completed successfully' in log and 'IndexReduction.dynamicStateSelectionWork failed' in log,'Wrong negative control failure');report['cases'].append(item);continue
                artifact=folder/(model+('_res.csv' if c['route']=='native' else '.fmu'));require(sha(artifact)==entry['artifact_sha256'],'Artifact changed')
                if c['route']=='native':
                    rows=list(csv.DictReader(artifact.open()));require(float(rows[0]['time'])==0 and float(rows[-1]['time'])==spec['stop'],'Native endpoint coverage');maxerror=Decimal(0);previous=-1.
                    for row in rows:
                        t=D(row['time']);require(float(t)>=previous and all(math.isfinite(float(v)) for v in row.values()),'Native time/value invalid');previous=float(t);events=[Decimal(1)] if model=='ScheduledResetCS' else [Decimal('.5'),Decimal('1.5')];options={sum(t>=e for e in events)}
                        for k,e in enumerate(events):
                            if abs(t-e)<=D(spec['event_neighborhood']):options|={k,k+1}
                        errors=[]
                        for n in options:
                            expected_values=ref(model,t,n);require(set(expected_values)<=set(row),'Missing native reference column');errors.append(max(abs(D(row[k])-v) for k,v in expected_values.items()))
                        maxerror=max(maxerror,min(errors))
                    require(maxerror<=D(spec['numerical_max_abs']),'Native error bound');native_points+=len(rows);worst=max(worst,maxerror);item.update(points=len(rows),max_abs=str(maxerror))
                else:
                    for name,h in entry['generated'].items():require(sha(folder/'generated'/name)==h,'Generated file changed')
                    with zipfile.ZipFile(artifact) as z:
                        require(z.read('modelDescription.xml')==(folder/'generated/modelDescription.xml').read_bytes(),'XML archive binding')
                        for name in entry['generated']:
                            if name!='modelDescription.xml':require(z.read('sources/'+name)==(folder/'generated'/name).read_bytes(),'Generated archive binding')
                    md=entry['metadata'];require(set(md['interfaces'])==({'CoSimulation'} if c['route']=='cs' else {'ModelExchange'}),'Wrong FMI interface');variables=md['variables'];primary={v['name']:v for v in variables if v['name'] in ['x','y','u','eventCount','eventStamp','eventInput']}
                    if variant=='candidate' and model not in ['ResetOutputStamp','ScheduledResetCS']:
                        control=next(e for e in s['cases'] if e['variant']=='control' and e['case']==c);controlv={v['name']:v for v in control['metadata']['variables']}
                        for name,v in primary.items():require(tuple(v.get(k,d) for k,d in [('type','Real'),('causality','local'),('variability','continuous')])==tuple(controlv[name].get(k,d) for k,d in [('type','Real'),('causality','local'),('variability','continuous')]),'Public metadata changed')
                    text=(folder/'generated'/(model+'_FMU.c')).read_text();match=re.search(r'fmi2ValueReference mapOutputReference2RealOutputDerivatives\([^)]*\)\s*\{(.*?)\n\}',text,re.S);require(match is not None,'Derivative map missing');mapping={int(x):int(y) for x,y in re.findall(r'case (\d+): return (-?\d+);',match.group(1))};continuous={int(v['valueReference']) for v in variables if v['type']=='Real' and v.get('causality')=='output' and v.get('variability','continuous')=='continuous'};discrete={int(v['valueReference']) for v in variables if v['type']=='Real' and v.get('causality')=='output' and v.get('variability')=='discrete'}
                    if variant=='candidate':
                        require(set(mapping)==continuous and not (set(mapping)&discrete),'Candidate derivative map eligibility differs');mapping_checks+=1
                        if c['route']=='cs':require(all(v in {int(x['valueReference']) for x in variables if x['type']=='Real'} for v in mapping.values()),'Mapped derivative reference missing')
                    item.update(continuous_derivative_refs=sorted(continuous),discrete_output_refs=sorted(discrete),mapped_refs=sorted(mapping))
                report['cases'].append(item)
            require(seen==expected and len(seen)==116,'Case coverage mismatch')
            expected_workers={e['folder'] for e in s['cases'] if e['case']['route']=='cs'};require({e['folder'] for e in s['workers']}==expected_workers and len(s['workers'])==40,'Worker coverage mismatch')
            for entry in s['workers']:
                case=next(c for c in s['cases'] if c['folder']==entry['folder']);model=case['case']['model'];folder=base/entry['folder']/'fmpy'
                if entry['status']=='SKIPPED_MISSING_FMU':require(entry['variant']=='control' and not case['artifact_exists'],'Invalid worker skip');report['workers'].append(dict(folder=entry['folder'],status='SKIPPED_MISSING_FMU'));continue
                require(entry['status']=='COMPLETED' and entry['exit']==0,'Worker did not complete');rows=list(csv.DictReader((folder/'trajectory.csv').open()));require(sha(folder/'trajectory.csv')==entry['csv_sha256'],'CSV changed');require([float(r['end']) for r in rows]==spec['worker_endpoints'],'FMI endpoint coverage');maxerror=Decimal(0);maxderror=Decimal(0);previous=0.
                for row in rows:
                    t=D(row['end']);require(float(row['point'])==previous and (not t or previous+(float(t)-previous)==float(t)),'FMI continuity mismatch');events=[Decimal(1)] if model=='ScheduledResetCS' else [Decimal('.5'),Decimal('1.5')];n=sum(t>=e for e in events);expected_values=ref(model,t,n)
                    if 'u' in row and 'u' not in expected_values:expected_values['u']=Decimal(1)
                    require(set(row)-{'point','end'}<=set(expected_values),'Unknown FMI variable');require(all(math.isfinite(float(v)) for v in row.values()),'Nonfinite FMI value');maxerror=max(maxerror,max(abs(D(row[k])-expected_values[k]) for k in row if k not in ['point','end']));previous=float(t)
                expected_derivatives={(t,name) for t in spec['worker_endpoints'] for name in entry['continuous_outputs']};require(len(entry['derivatives'])==len(expected_derivatives),'Derivative count mismatch');observed=set()
                for item in entry['derivatives']:
                    require('value' in item,'Derivative API failure');key=(item['time'],item['name']);require(key not in observed,'Duplicate derivative observation');observed.add(key);t=D(item['time']);expected_derivative=Decimal(1) if model=='ContinuousOutput' else ref(model,t,int(t>=1) if model=='ScheduledResetCS' else sum(t>=e for e in [Decimal('.5'),Decimal('1.5')]))['der(x)'];maxderror=max(maxderror,abs(D(item['value'])-expected_derivative))
                require(observed==expected_derivatives,'Derivative coverage differs');require(not observed or entry['maxOutputDerivativeOrder']>=1,'Derivative capability absent');require(maxerror<=D(spec['numerical_max_abs']) and maxderror<=D(spec['numerical_max_abs']),'FMI value/derivative numerical failure')
                alias=entry['alias'];require(sha(Path(alias['source']))==case['artifact_sha256']==alias['source_sha256'] and sha(Path(alias['destination']))==alias['destination_sha256']==entry['fmu_sha256'],'FMU worker binding mismatch');loaded=[]
                with zipfile.ZipFile(alias['destination']) as z:
                    binaries=[n for n in z.namelist() if n.startswith('binaries/') and n.endswith('.dylib')];require(len(binaries)==2,'FMU alias count');binarybytes=[z.read(n) for n in binaries];require(binarybytes[0]==binarybytes[1],'FMU alias bytes differ')
                    for name in binaries:require((folder/'unpacked'/name).read_bytes()==z.read(name),'Extracted binary mismatch')
                    log=(folder/'worker.log').read_text();loaded=[n for n in binaries if re.search(r'^dyld\[\d+\]: <[^>]+> '+re.escape(str(folder/'unpacked'/n))+r'$',log,re.M)]
                require(len(loaded)==1,'Actual FMU load missing/ambiguous');worker_points+=len(rows);derivative_points+=len(observed);worst=max(worst,maxerror);dworst=max(dworst,maxderror);report['workers'].append(dict(folder=entry['folder'],status='PASS',points=len(rows),max_abs=str(maxerror),derivative_points=len(observed),max_derivative_abs=str(maxderror),loaded_binary=loaded[0]))
            f=base/'candidate/ResetOutputStamp-cs/fmpy/trajectory.csv';g=base/'candidate/ResetOutputStamp-cs-repeat/fmpy/trajectory.csv';require(f.read_bytes()==g.read_bytes(),'Candidate repeat differs')
            require(b['protected_before']==b['protected_after']==s['protected_before']==s['protected_after'] and len(s['protected_before'])==7,'Protected evidence differs')
            for path,h in s['protected_after'].items():require(sha(Path(path))==h,'Protected installation changed')
            for path,h in b['original_link_inputs'].items():require(sha(Path(path))==h,'Original build file changed')
            for variant in spec['variants']:
                meta=b['variants'][variant];require(sha(Path(meta['prefix'])/'lib/omc/libOpenModelicaCompiler.dylib')==meta['compiler_sha256'],'Compiler library changed')
                for name,h in meta['objects'].items():require(sha(buildroot/variant/'objects'/name)==h,'Rebuilt object changed')
                for name,h in meta['generated'].items():require(sha(buildroot/variant/'c_files'/name)==h,'Generated compiler source changed')
            report.update(status='CANDIDATE_PASS',cases=report['cases'],candidate_artifacts=58,control_artifacts=55,preserved_control_failures=3,native_points=native_points,worker_points=worker_points,derivative_points=derivative_points,max_state_output_abs=str(worst),max_output_derivative_abs=str(dworst),candidate_mapping_checks=mapping_checks,workers_pass=sum(w['status']=='PASS' for w in report['workers']),workers_skipped=3,candidate_repeat_identity=True,protected_files_unchanged=7,original_build_files_unchanged=len(b['original_link_inputs']))
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','workers']},indent=2))
if __name__=='__main__':main()
