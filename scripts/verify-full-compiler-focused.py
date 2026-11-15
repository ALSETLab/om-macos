#!/usr/bin/env python3
"""Independently check fresh-compiler artifacts, analytic values, maps and loader binding."""
import argparse
import csv
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import re
import runpy
import subprocess
from xml.etree import ElementTree as ET
import zipfile

PROJECT = Path(__file__).resolve().parents[1]

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def require(value, message):
    if not value:
        raise ValueError(message)

def D(value):
    return Decimal.from_float(float(value))

def variables(xml):
    tree = ET.fromstring(xml)
    return tree, [dict(**v.attrib, type=v[0].tag) for v in tree.find('ModelVariables')]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), 'Fresh report required')
    root = args.root.resolve()
    summary = json.loads((root/'summary.json').read_text())
    spec = json.loads((PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_text())
    reference = runpy.run_path(str(PROJECT/'scripts/verify-discrete-output.py'))['native_reference']
    baseline = PROJECT/'results/discrete-output-fix-20261114/tests/candidate'
    report = dict(status='RUNNING', script_sha256=sha(__file__), reference_sha256=sha(PROJECT/'scripts/verify-discrete-output.py'), summary_sha256=sha(root/'summary.json'), cases=[])
    native_points = fmi_points = derivative_points = maps = workers = 0
    worst = derivative_worst = Decimal(0)
    try:
        require(summary['status']=='COLLECTED', 'Collection incomplete')
        frozen=subprocess.check_output(['git','show','ee8fe79:research/DISCRETE-OUTPUT-REPAIR.json'],cwd=PROJECT)
        require(frozen==(PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_bytes(), 'Frozen matrix differs')
        for path, h in summary['inputs'].items():
            require(sha(PROJECT/path)==h, 'Changed collector input: '+path)
        for command in summary['commands']:
            require(command['exit']==0 and sha(root/command['log'])==command['sha256'], 'Command/log binding differs')
        prefix=Path(summary['prefix'])
        require(sha(prefix/'bin/omc')==summary['omc_sha256'] and sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib')==summary['compiler_sha256'], 'Compiler changed')
        expected={(m,r,False) for m in spec['models'] for r in spec['routes']}|{(spec['repeat_model'],'cs',True)}
        seen=set()
        with localcontext() as context:
            context.prec=50
            for entry in summary['cases']:
                case=entry['case']; model=case['model']; route=case['route']; folder=root/entry['folder']; key=(model,route,case['repeat'])
                require(key not in seen, 'Duplicate case');seen.add(key)
                require((folder/(model+'.mo')).read_bytes()==(PROJECT/'models/discrete-output'/(model+'.mo')).read_bytes(), 'Model changed')
                log=(folder/'compiler.log').read_text()
                loaded=set(re.findall(r'^dyld\[\d+\]: <[^>]+> (.*libOpenModelicaCompiler\.dylib)$',log,re.M))
                require(loaded=={str(prefix/'lib/omc/libOpenModelicaCompiler.dylib')}, 'Wrong compiler loaded')
                artifact=root/entry['artifact']
                require(entry['artifact_exists'] and sha(artifact)==entry['artifact_sha256'], 'Missing/changed artifact')
                item=dict(folder=entry['folder'],status='PASS')
                events=[Decimal(1)] if model=='ScheduledResetCS' else [Decimal('.5'),Decimal('1.5')]
                if route=='native':
                    rows=list(csv.DictReader(artifact.open()))
                    require(float(rows[0]['time'])==0 and float(rows[-1]['time'])==spec['stop'], 'Native endpoints')
                    previous=-1.; maximum=Decimal(0)
                    for row in rows:
                        t=D(row['time']);require(float(t)>=previous and all(math.isfinite(float(v)) for v in row.values()), 'Invalid native values/time');previous=float(t)
                        options={sum(t>=e for e in events)}
                        for k,e in enumerate(events):
                            if abs(t-e)<=D(spec['event_neighborhood']):options|={k,k+1}
                        errors=[]
                        for n in options:
                            values=reference(model,t,n);require(set(values)<=set(row),'Missing native observation')
                            errors.append(max(abs(D(row[k])-v) for k,v in values.items()))
                        maximum=max(maximum,min(errors))
                    require(maximum<=D(spec['numerical_max_abs']), 'Native error bound')
                    native_points+=len(rows);worst=max(worst,maximum)
                    item.update(points=len(rows),max_abs=str(maximum),pr22_csv_identical=artifact.read_bytes()==(baseline/entry['folder']/artifact.name).read_bytes())
                else:
                    for name,h in entry['generated'].items():require(sha(folder/'generated'/name)==h, 'Generated file changed')
                    with zipfile.ZipFile(artifact) as z:
                        for name in entry['generated']:
                            require(z.read(name if name=='modelDescription.xml' else 'sources/'+name)==(folder/'generated'/name).read_bytes(), 'FMU archive/source mismatch')
                    tree, vs=variables((folder/'generated/modelDescription.xml').read_bytes())
                    require(tree.get('fmiVersion')=='2.0' and {k for k in ['ModelExchange','CoSimulation'] if tree.find(k) is not None}==({'CoSimulation'} if route=='cs' else {'ModelExchange'}), 'FMI interface mismatch')
                    _,oldvs=variables((baseline/entry['folder']/'generated/modelDescription.xml').read_bytes())
                    public=lambda seq:{v['name']:(v['type'],v.get('causality','local'),v.get('variability','continuous')) for v in seq if v['name'] in ['x','y','u','eventCount','eventStamp','eventInput']}
                    require(public(vs)==public(oldvs), 'Primary metadata changed')
                    continuous={int(v['valueReference']) for v in vs if v['type']=='Real' and v.get('causality')=='output' and v.get('variability','continuous')=='continuous'}
                    discrete={int(v['valueReference']) for v in vs if v['type']=='Real' and v.get('causality')=='output' and v.get('variability')=='discrete'}
                    text=(folder/'generated'/(model+'_FMU.c')).read_text()
                    match=re.search(r'fmi2ValueReference mapOutputReference2RealOutputDerivatives\([^)]*\)\s*\{(.*?)\n\}',text,re.S)
                    require(match is not None,'Derivative map missing')
                    pairs=re.findall(r'case (\d+): return (-?\d+);',match.group(1));mapping={int(k):int(v) for k,v in pairs}
                    require(len(mapping)==len(pairs) and set(mapping)==continuous and not(set(mapping)&discrete), 'Invalid derivative eligibility')
                    if route=='cs':require(set(mapping.values())<={int(v['valueReference']) for v in vs if v['type']=='Real'},'Missing derivative target')
                    maps+=1;item.update(continuous_refs=sorted(continuous),discrete_refs=sorted(discrete),mapping=mapping)
                    if route=='cs':
                        out=folder/'fmpy';worker=json.loads((out/'result.json').read_text())
                        require(sha(out/'result.json')==entry['worker_report_sha256'] and sha(out/'trajectory.csv')==entry['worker_csv_sha256']==worker['csv_sha256'], 'Worker report/CSV mismatch')
                        require(worker['status']=='COMPLETED','Worker incomplete')
                        rows=list(csv.DictReader((out/'trajectory.csv').open()))
                        require([float(r['end']) for r in rows]==spec['worker_endpoints'],'FMI endpoints mismatch')
                        selected={v['name'] for v in vs if v['name'] in ['x','y','u','eventCount','eventStamp','eventInput']}
                        continuous_names={v['name'] for v in vs if v['type']=='Real' and v.get('causality')=='output' and v.get('variability','continuous')=='continuous'}
                        require(set(worker['continuous_outputs'])==continuous_names,'Continuous output coverage differs')
                        previous=0.;maximum=Decimal(0)
                        for row in rows:
                            t=D(row['end']);require(float(row['point'])==previous and previous+(float(t)-previous)==float(t),'Noncontiguous worker step')
                            require(set(row)==selected|{'point','end'} and all(math.isfinite(float(v)) for v in row.values()),'FMI columns/value invalid')
                            values=reference(model,t,sum(t>=e for e in events))
                            if 'u' in selected:values['u']=Decimal(1)
                            require(selected<=set(values),'Unknown FMI observation')
                            maximum=max(maximum,max(abs(D(row[k])-values[k]) for k in selected));previous=float(t)
                        derivatives={(t,n) for t in spec['worker_endpoints'] for n in continuous_names};observed=set();dmaximum=Decimal(0)
                        for obs in worker['derivatives']:
                            require('value' in obs and math.isfinite(obs['value']),'Derivative API failure')
                            k=(obs['time'],obs['name']);require(k not in observed,'Duplicate derivative');observed.add(k)
                            t=D(obs['time']);value=Decimal(1) if model=='ContinuousOutput' else reference(model,t,sum(t>=e for e in events))['der(x)']
                            dmaximum=max(dmaximum,abs(D(obs['value'])-value))
                        require(observed==derivatives and (not derivatives or worker['maxOutputDerivativeOrder']>=1),'Missing derivative observations/capability')
                        require(maximum<=D(spec['numerical_max_abs']) and dmaximum<=D(spec['numerical_max_abs']),'FMI numerical bound')
                        alias=entry['alias'];require(sha(alias['source'])==entry['artifact_sha256']==alias['source_sha256'] and sha(alias['destination'])==alias['destination_sha256']==worker['fmu_sha256'],'FMU alias binding')
                        with zipfile.ZipFile(alias['destination']) as z:
                            binaries=[n for n in z.namelist() if n.startswith('binaries/') and n.endswith('.dylib')]
                            require(len(binaries)==2 and z.read(binaries[0])==z.read(binaries[1]),'FMU alias binary mismatch')
                            for name in binaries:require((out/'unpacked'/name).read_bytes()==z.read(name),'Extracted binary mismatch')
                        loaded=[n for n in binaries if re.search(r'^dyld\[\d+\]: <[^>]+> '+re.escape(str(out/'unpacked'/n))+r'$',(out/'worker.log').read_text(),re.M)]
                        require(len(loaded)==1,'Worker actual module mismatch')
                        fmi_points+=len(rows);derivative_points+=len(observed);workers+=1;worst=max(worst,maximum);derivative_worst=max(derivative_worst,dmaximum)
                        item.update(points=len(rows),max_abs=str(maximum),derivative_points=len(observed),max_derivative_abs=str(dmaximum),loaded_binary=loaded[0],pr22_csv_identical=(out/'trajectory.csv').read_bytes()==(baseline/entry['folder']/'fmpy/trajectory.csv').read_bytes())
                report['cases'].append(item)
            require(seen==expected and len(seen)==58 and workers==20 and maps==39,'Incomplete coverage')
            require((root/'ResetOutputStamp-cs/fmpy/trajectory.csv').read_bytes()==(root/'ResetOutputStamp-cs-repeat/fmpy/trajectory.csv').read_bytes(),'Repeat differs')
        report.update(status='PASS',artifacts=58,native_points=native_points,fmi_points=fmi_points,derivative_points=derivative_points,mapping_checks=maps,workers=workers,max_abs=str(worst),max_derivative_abs=str(derivative_worst),pr22_native_identities=sum(c.get('pr22_csv_identical',False) for c in report['cases'] if c['folder'].endswith('-native')),pr22_cs_identities=sum(c.get('pr22_csv_identical',False) for c in report['cases'] if not c['folder'].endswith('-native')),candidate_repeat_identity=True)
    except Exception as error:
        report.update(status='FAIL',error=repr(error));raise
    finally:
        args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2))

if __name__=='__main__':
    main()
