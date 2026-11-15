#!/usr/bin/env python3
"""Verify broader stage binding, actual loaders and independent coupled references."""
import argparse
from decimal import localcontext
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import zipfile

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'scripts'))

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(v,m):
    if not v:raise ValueError(m)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();root=a.root.resolve();require(not a.output.exists(),'Fresh report required')
    broad=root/'regression-cs-03';prior=root/'regression-02';j=json.loads((broad/'summary.json').read_text());prefix=Path(j['prefix']);report=dict(status='RUNNING',verifier_sha256=sha(__file__),stages=[],compiler_loads={},coupled=[])
    try:
        require(j['status']=='PASS','Regression incomplete');require(sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib')==j['compiler_sha256'],'Compiler changed')
        for name,h in j['inputs'].items():require(sha(PROJECT/name)==h,'Executed input changed: '+name)
        require(sha(prior/'summary.json')==j['continuation']['summary_sha256'] and sha(prior/'me-export/native/result.csv')==j['continuation']['reference_sha256'],'Continuation binding changed')
        for stage in j['stages']:
            summary=Path(stage['summary']);summary=summary if summary.is_absolute() else broad/summary
            require(stage['exit']==0 and stage['status']=='PASS' and sha(summary)==stage['summary_sha256'],'Stage changed')
            parent=prior if stage.get('preserved_completed_stage') else broad
            require(sha(parent/(stage['name']+'.log'))==stage['log_sha256'],'Stage log changed')
            report['stages'].append(dict(name=stage['name'],summary_sha256=sha(summary),status='PASS'))
        require([s['name'] for s in j['stages']]==['models','me-export','cs-build','cs-repeat','cs-only','coupled'],'Stage coverage mismatch')
        for parent in [prior,broad]:
            for log in parent.rglob('*.log'):
                if 'CMakeFiles' in log.parts:continue
                loaded=set(re.findall(r'^dyld\[\d+\]: <[^>]+> (.*libOpenModelicaCompiler\.dylib)$',log.read_text(errors='replace'),re.M))
                if loaded:
                    require(loaded=={str(prefix/'lib/omc/libOpenModelicaCompiler.dylib')},'Foreign compiler loaded')
                    report['compiler_loads'][str(log.relative_to(root))]=dict(sha256=sha(log),loaded=sorted(loaded))
        require(len(report['compiler_loads'])>=13,'Missing compiler load coverage')
        modelhelper=runpy.run_path(str(PROJECT/'scripts/check-openipsl.py'))
        models=json.loads((prior/'models/summary.json').read_text());require(models['status']=='PASS' and len(models['cases'])==4,'Native cases incomplete')
        report['native_models']=[]
        for case in models['cases']:
            require(case['status']=='PASS' and case['build']['exit_code']==0 and 'reused_previously_verified_executable' not in case['build'],'Native model not built fresh')
            rows=[]
            for run in case['runs']:
                require(run['exit_code']==0,'Native run failed');p=Path(next(v[3:] for v in run['command'] if v.startswith('-r=')))
                rows.append(modelhelper['read_result'](p,case['stop_time'],case['signals']))
            require(len(rows)==2,'Native tolerance coverage')
            comparison=modelhelper['compare'](*rows,case['stop_time'],case['signals']);require(comparison==case['comparison'] and comparison['pass'],'Tolerance check differs')
            report['native_models'].append(dict(name=case['name'],runs=2,compared_points=comparison['compared_points']))
        for name,key in [('cs-repeat','identical_within_each_case'),('cs-only','identical_within_each_host')]:
            s=json.loads((broad/name/'summary.json').read_text());require(s['status']=='PASS' and all(s[key].values()),'CS repeat identity failure')
        derivatives=json.loads((broad/'cs-only/output-derivatives.json').read_text());require(derivatives['pass'] and len(derivatives['points'])==7 and all(p['pass'] for p in derivatives['points']),'SMIB derivatives fail')
        croot=broad/'coupled';c=json.loads((croot/'summary.json').read_text());helper=runpy.run_path(str(PROJECT/'scripts/verify-coupled-guard.py'));points=0;maxsample=maxnative=maxhost=0.
        require(c['status']=='PASS' and len(c['cases'])==8 and len(c['native'])==2 and len(c['repeats'])==8 and all(x['exit']==0 for x in c['commands']),'Coupled coverage failure')
        with localcontext() as ctx:
            ctx.prec=50
            for case in c['cases']:
                h,d=case['step'],case['directGain'];hostrows={}
                for host,res in case['hosts'].items():
                    p=croot/Path(res['csv']).name;require(sha(p)==res['csv_sha256'],'Coupled CSV changed');rows=helper['grid'](p,h);hostrows[host]=rows
                    errors=helper['errors'](rows,helper['recurrence'](h,d));require(max(errors.values())<=2e-7,'Independent recurrence failed');maxsample=max(maxsample,max(errors.values()));points+=len(rows)
                    require(max(abs(errors[k]-res['recurrence_errors'][k]) for k in errors)<1e-13,'Coupled reported errors differ')
                    report['coupled'].append(dict(host=host,gain=d,step=h,points=len(rows),errors=errors))
                difference=max(abs(x[k]-y[k]) for x,y in zip(hostrows['fmpy'],hostrows['modelica-fmi']) for k in ['x','z','y']);require(difference<=2e-7,'Cross-host bound');maxhost=max(maxhost,difference)
            for native in c['native']:
                p=croot/('native-'+str(native['directGain'])+'.csv');require(sha(p)==native['csv_sha256'],'Native coupled CSV changed');rows=helper['grid'](p,.0125);errors=helper['errors'](rows,helper['continuous']([r['time'] for r in rows],native['directGain']));require(max(errors.values())<=1e-7,'Independent native coupled reference failed');maxnative=max(maxnative,max(errors.values()));points+=len(rows)
            for repeat in c['repeats']:
                p=croot/Path(repeat['csv']).name;original=croot/(repeat['host']+'-d'+str(repeat['directGain'])+'-h0.0125.csv');require(p.read_bytes()==original.read_bytes() and sha(p)==repeat['csv_sha256'],'Coupled repeat differs');points+=len(helper['grid'](p,.0125))
        require(points==7026 and sum(x['reversed_fmpy_step_order'] for x in c['repeats'])==2,'Coupled grid/reversed order count')
        library=next(Path(p) for p in j['protected_before'] if p.endswith('/libModelicaFMI.dylib'));library_loads=0;fmu_loads=0
        for log in broad.rglob('*.log'):
            text=log.read_text(errors='replace');loaded=re.findall(r'^dyld\[\d+\]: <[^>]+> (.+/libModelicaFMI\.dylib)$',text,re.M)
            for p in loaded:require(Path(p)==library and sha(p)==j['protected_before'][str(library)],'Wrong Modelica-FMI runtime loaded');library_loads+=1
        require(library_loads>=22,'Missing Modelica-FMI runtime load coverage')
        for name in ['StageA','StageB']:
            repair=c['runtime_repairs'][name];require(repair['input_guard']=='unsigned-invalid-sentinel-v2' and not repair.get('elapsed_clock') and not repair.get('tiny_initial_step'),'Wrong coupled runtime policy')
            with zipfile.ZipFile(croot/'export'/(name+'.fmu')) as z:old={n[len('sources/'):]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')}
            sources=croot/('runtime-'+name)/'unpacked/sources';new={str(p.relative_to(sources)):sha(p) for p in sources.rglob('*') if p.is_file()}
            require(sorted(p for p in old.keys()|new.keys() if old.get(p)!=new.get(p))==['fmi-export/fmu2_model_interface.c'],'Unexpected coupled runtime source change')
            with zipfile.ZipFile(croot/(name+'_ARM64.fmu')) as z:
                binary=z.read('binaries/aarch64-darwin/'+name+'.dylib');require(binary==z.read('binaries/darwin64/'+name+'.dylib'),'FMU alias differs');expected=hashlib.sha256(binary).hexdigest()
            for log in croot.glob('modelica-fmi-*.log'):
                paths=re.findall(r'^dyld\[\d+\]: <[^>]+> (.+/'+name+r'\.dylib)$',log.read_text(),re.M);require(len(paths)==1 and Path(paths[0]).is_relative_to(croot/'import/Resources/FMUs') and sha(paths[0])==expected,'Wrong actual coupled FMU loaded');fmu_loads+=1
        before=json.loads((root/'protected-before.json').read_text());require(all(sha(p)==h for p,h in before.items()),'Original app changed');require(j['protected_before']==j['protected_after'] and all(sha(p)==h for p,h in j['protected_after'].items()),'Regression dependency changed')
        report.update(status='PASS',native_runs=8,coupled_points=points,coupled_max_sampled=maxsample,coupled_max_native=maxnative,coupled_max_host=maxhost,coupled_repeat_identities=8,modelica_fmi_actual_loads=library_loads,coupled_actual_fmu_loads=fmu_loads,smib_derivative_values=21,protected_original_files=7)
    except Exception as error:
        report.update(status='FAIL',error=repr(error));raise
    finally:a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['coupled','compiler_loads','stages']},indent=2))

if __name__=='__main__':main()
