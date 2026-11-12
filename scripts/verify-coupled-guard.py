#!/usr/bin/env python3
"""Independently verify the corrected-guard two-FMU acceptance and artifact binding."""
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
import xml.etree.ElementTree as ET
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
SIGNALS = ['x', 'z', 'y']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def grid(path, h):
    with path.open() as stream:
        rows = [{key:float(row[key]) for key in ['time']+SIGNALS} for row in csv.DictReader(stream)]
    require(rows and all(math.isfinite(v) for row in rows for v in row.values()), 'Empty/nonfinite CSV')
    require(all(b['time']>=a['time']-1e-12 for a,b in zip(rows,rows[1:])), 'Nonmonotone CSV')
    selected = []
    for n in range(round(5/h)+1):
        candidates = [row for row in rows if abs(row['time']-n*h)<1e-8]
        require(candidates, 'Incomplete grid')
        selected.append(candidates[-1])  # Post-event value at duplicated Modelica grid times.
    return selected


def recurrence(h, gain):
    step, d = Decimal.from_float(h), Decimal.from_float(gain)
    ea, eb = (-step).exp(), (-2*step).exp()
    x, z = Decimal(1), Decimal('.5')
    y = x+d*z
    rows = [dict(x=x,z=z,y=y)]
    for _ in range(round(5/h)):
        held_a, held_b = z, y
        x = held_a+(x-held_a)*ea
        z = held_b/2+(z-held_b/2)*eb
        y = x+d*held_a
        rows.append(dict(x=x,z=z,y=y))
    return rows


def continuous(times, gain):
    # Independent two-eigenvalue form, using x(0)=1 and x'(0)=-1/2.
    d = Decimal.from_float(gain)
    gap = ((1-d)**2+4).sqrt()
    plus, minus = ((-3+d+gap)/2), ((-3+d-gap)/2)
    weight = (Decimal('-.5')-minus)/gap
    rows = []
    for time in times:
        t = Decimal.from_float(time)
        a, b = weight*(plus*t).exp(), (1-weight)*(minus*t).exp()
        x = a+b
        z = (1+plus)*a+(1+minus)*b
        rows.append(dict(x=x,z=z,y=x+d*z))
    return rows


def errors(actual, exact):
    return {key:max(float(abs(Decimal.from_float(row[key])-ref[key])) for row,ref in zip(actual,exact))
            for key in SIGNALS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--preflight',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--loader-log',type=Path,required=True,help='DYLD_PRINT_LIBRARIES log from a separate finest-step repeat')
    args = parser.parse_args()
    root = args.root.resolve()
    require(not args.output.exists(),'Use a new verification report filename')
    summary = json.loads((root/'summary.json').read_text())
    before = json.loads(args.preflight.read_text())
    require(summary['status']=='PASS','Coupled runner did not pass')
    require(sha(PROJECT/'scripts/run-coupled-cs.py')==before['runner_sha256'],'Runner changed since preflight')
    require(sha(PROJECT/'models/CoupledCSReference.mo')==before['model_sha256']==summary['source_sha256'],'Model changed')
    require(len(summary['commands'])==34 and all(c['exit']==0 for c in summary['commands']),'Command count/status mismatch')
    require(len(summary['cases'])==8 and len(summary['native'])==2 and len(summary['repeats'])==8,'Run count mismatch')
    results, native_results, convergence = [], [], []
    grids = {}
    points, worst_report_difference = 0, 0.
    with localcontext() as context:
        context.prec = 50
        for case in summary['cases']:
            h,d = case['step'],case['directGain']
            for host, result in case['hosts'].items():
                path = root/Path(result['csv']).name
                require(sha(path)==result['csv_sha256'],'CSV hash mismatch')
                observed = grid(path,h)
                sampled = errors(observed,recurrence(h,d))
                smooth = errors(observed,continuous([row['time'] for row in observed],d))
                require(max(sampled.values())<=2e-7,'Exact sampled recurrence failure')
                difference = max(abs(sampled[k]-result['recurrence_errors'][k]) for k in SIGNALS)
                worst_report_difference = max(worst_report_difference,difference)
                require(difference<1e-13,'Independent error report mismatch')
                require(max(abs(smooth[k]-result['continuous_errors'][k]) for k in SIGNALS)<1e-13,
                        'Continuous eigenvalue reference disagrees')
                grids[(host,d,h)] = observed
                points += len(observed)
                results.append(dict(host=host,directGain=d,step=h,points=len(observed),sampled_errors=sampled,
                                    continuous_errors=smooth,csv_sha256=sha(path)))
            a,b = (grids[(host,d,h)] for host in ['fmpy','modelica-fmi'])
            cross = max(abs(x[key]-y[key]) for x,y in zip(a,b) for key in SIGNALS)
            require(cross<=2e-7,'Cross-host error limit exceeded')
            require(abs(cross-max(case['host_errors'].values()))<1e-14,'Cross-host report mismatch')
        for result in summary['native']:
            d = result['directGain']
            path = root/f'native-{d}.csv'
            require(sha(path)==result['csv_sha256'],'Native CSV hash mismatch')
            observed = grid(path,.0125)
            error = errors(observed,continuous([r['time'] for r in observed],d))
            require(max(error.values())<=1e-7,'Native reference error exceeded')
            points += len(observed)
            native_results.append(dict(directGain=d,points=len(observed),errors=error,csv_sha256=sha(path)))
        for d in [0.,.25]:
            for host in ['fmpy','modelica-fmi']:
                group = [r for r in results if r['host']==host and r['directGain']==d]
                measures = [max(r['continuous_errors'].values()) for r in group]
                ratios = [a/b for a,b in zip(measures,measures[1:])]
                require(all(1.7<=r<=2.3 for r in ratios) and measures[-1]<=.005,'Convergence check failed')
                convergence.append(dict(host=host,directGain=d,ratios=ratios,finest_error=measures[-1]))
    for repeat in summary['repeats']:
        host,d = repeat['host'],repeat['directGain']
        path = root/Path(repeat['csv']).name
        original = root/f'{host}-d{d}-h0.0125.csv'
        require(path.read_bytes()==original.read_bytes() and sha(path)==repeat['csv_sha256'],'Repeat differs')
        points += len(grid(path,.0125))
    require(sum(r['reversed_fmpy_step_order'] for r in summary['repeats'])==2,'Reversed-order coverage missing')
    helper = runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))
    artifact_checks = []
    for name in ['StageA','StageB']:
        original = root/'export'/(name+'.fmu')
        sources = root/('runtime-'+name)/'unpacked/sources'
        with zipfile.ZipFile(original) as archive:
            old = {p[len('sources/'):]:hashlib.sha256(archive.read(p)).hexdigest()
                   for p in archive.namelist() if p.startswith('sources/') and not p.endswith('/')}
        new = {str(p.relative_to(sources)):sha(p) for p in sources.rglob('*') if p.is_file()}
        changed = [p for p in sorted(old.keys()|new.keys()) if old.get(p)!=new.get(p)]
        expected=['fmi-export/fmu2_model_interface.c'] + (['simulation/solver/cvode_solver.c','simulation/solver/cvode_solver.h'] if summary['runtime_repairs'][name].get('elapsed_clock') else ['simulation/solver/cvode_solver.c'] if summary['runtime_repairs'][name].get('tiny_initial_step') else [])
        require(len(old)==264 and changed==expected,'Unexpected generated source changes')
        interface = (sources/'fmi-export/fmu2_model_interface.c').read_text()
        require('mapInputReference2InputNumber(vr[i]) != (fmi2ValueReference)-1' in interface,
                'Corrected guard missing')
        require('mapInputReference2InputNumber(vr[i]) >= 0' not in interface,'Legacy guard present')
        repair = summary['runtime_repairs'][name]
        require(repair['input_guard']=='unsigned-invalid-sentinel-v2','Wrong helper generation')
        require(sha(original)==repair['original_sha256'] and sha(root/('runtime-'+name)/(name+'.fmu'))==repair['rebuilt_sha256'],
                'Source/rebuilt FMU hash mismatch')
        wrapper_path = root/'import'/('Imported'+name+'.mo')
        original_wrapper = wrapper_path.with_suffix('.mo.original')
        wrapper = wrapper_path.read_text()
        require(wrapper==helper['fix_initialization'](original_wrapper.read_text()),'Unexpected generated wrapper edit')
        location = re.search(r'modelica://Imported'+name+r'/Resources/FMUs/([^"/]+)',wrapper).group(1)
        imported = root/'import/Resources/FMUs'/location
        fmu = root/(name+'_ARM64.fmu')
        require(sha(fmu)==summary['fmus'][name]['destination_sha256'],'Compatibility FMU hash mismatch')
        with zipfile.ZipFile(fmu) as archive:
            xml = ET.fromstring(archive.read('modelDescription.xml'))
            require(xml.find('CoSimulation') is not None and xml.find('ModelExchange') is None,'Not CS-only')
            require(float(xml.find('DefaultExperiment').get('tolerance'))==1e-12,'Exported tolerance changed')
            require(xml.get('guid') in wrapper,'Generated wrapper GUID mismatch')
            members = [p for p in archive.namelist() if not p.endswith('/')]
            require(all((imported/p).read_bytes()==archive.read(p) for p in members),'Imported resource bytes differ')
            binary = archive.read(f'binaries/darwin64/{name}.dylib')
            require(binary==archive.read(f'binaries/aarch64-darwin/{name}.dylib'),'Platform binary alias differs')
        artifact_checks.append(dict(model=name,source_files=264,changed_sources=changed,
            imported_files_identical=len(members),fmu_sha256=sha(fmu),wrapper_sha256=sha(wrapper_path),
            original_wrapper_sha256=sha(original_wrapper),guid=xml.get('guid'),
            binary_sha256=hashlib.sha256(binary).hexdigest()))
    protected_after = {p:sha(Path(p)) for p in before['protected_before']}
    require(protected_after==before['protected_before'],'Protected installation file changed')
    tolerance_logs = {}
    for log in sorted(root.glob('*.log')):
        if log.name.startswith(('fmpy-','modelica-fmi-')):
            found = re.findall(r'CVODE Using relative error tolerance ([\deE+.-]+)',log.read_text())
            require(len(found)==2 and all(float(t)==1e-12 for t in found),'Effective tolerance/count mismatch: '+log.name)
            tolerance_logs[log.name] = len(found)
    require(len(tolerance_logs)==24,'Host log count mismatch')
    linkage = subprocess.check_output(['otool','-l',str(root/'import/CoupledFMU')],text=True)
    rpaths = re.findall(r'cmd LC_RPATH\n.*?path (.+?) \(offset',linkage,re.S)
    runtime_candidates = [Path(p)/'libModelicaFMI.dylib' for p in rpaths if (Path(p)/'libModelicaFMI.dylib').is_file()]
    require(runtime_candidates, 'No Modelica-FMI library found in executable rpaths')
    package_library = next(Path(p) for p in before['protected_before']
                           if '/libraries/FMI/' in p and p.endswith('/libModelicaFMI.dylib'))
    loader_text = args.loader_log.read_text()
    loaded = re.findall(r'^dyld\[\d+\]: <[^>]+> (.+/libModelicaFMI\.dylib)$', loader_text, re.M)
    require(len(loaded)==1, 'Expected one loaded Modelica-FMI library')
    loaded_path = Path(loaded[0])
    require(loaded_path.resolve()==runtime_candidates[0].resolve(), 'Loaded library differs from rpath resolution')
    require(sha(loaded_path)==sha(package_library)==before['protected_before'][str(package_library)],
            'Loaded Modelica-FMI bytes differ from the protected package library')
    loaded_fmus = []
    for item in artifact_checks:
        name = item['model']
        paths = re.findall(r'^dyld\[\d+\]: <[^>]+> (.+/'+name+r'\.dylib)$', loader_text, re.M)
        require(len(paths)==1 and Path(paths[0]).is_relative_to(root/'import/Resources/FMUs'), 'FMU loader path mismatch')
        require(sha(Path(paths[0]))==item['binary_sha256'], 'Loaded FMU binary hash mismatch')
        loaded_fmus.append(dict(model=name,path=paths[0],sha256=item['binary_sha256']))
    loader_csv = args.loader_log.parent/'modelica-fmi.csv'
    require(loader_csv.read_bytes()==(root/'modelica-fmi-d0.25-h0.0125.csv').read_bytes(), 'Loader repeat changed output')
    require(len(re.findall(r'CVODE Using relative error tolerance 1.000000e-12', loader_text))==2,
            'Loader repeat solver tolerance mismatch')
    loader_check = dict(library=str(loaded_path),library_sha256=sha(loaded_path),
        identical_to_protected_package_library=True,fmus=loaded_fmus,
        repeat_identical=True,csv_sha256=sha(loader_csv),log_sha256=sha(args.loader_log),points=401)
    require(points==7026,'Unexpected compared grid count')
    output = dict(status='PASS',decimal_precision=50,primary_host_runs=16,repeat_host_runs=8,native_runs=2,
        compared_grid_points=points,signals=SIGNALS,worst_sampled_error=max(max(r['sampled_errors'].values()) for r in results),
        worst_native_error=max(max(r['errors'].values()) for r in native_results),
        worst_cross_host_error=max(max(c['host_errors'].values()) for c in summary['cases']),
        worst_float_report_difference=worst_report_difference,results=results,native=native_results,convergence=convergence,
        identical_repeats=8,reversed_fmpy_runs=2,artifact_checks=artifact_checks,
        effective_solver_tolerance_instances=sum(tolerance_logs.values()),executable_rpaths=rpaths,loader_check=loader_check,
        protected_after=protected_after,protected_unchanged=True,summary_sha256=sha(root/'summary.json'),
        preflight_sha256=sha(args.preflight),verifier_sha256=sha(Path(__file__)))
    args.output.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:output[k] for k in ['status','compared_grid_points','worst_sampled_error','worst_native_error',
        'worst_cross_host_error','worst_float_report_difference','identical_repeats','effective_solver_tolerance_instances']},indent=2))


if __name__=='__main__':
    main()
