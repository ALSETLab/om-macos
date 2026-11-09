#!/usr/bin/env python3
"""Replay one CS FMU against its exact held-input solution and a local repair."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import zipfile

PROJECT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def worker(fmu, fixture, output, clock):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    issues = validate_fmu(str(fmu))
    if issues:
        raise ValueError(issues)
    md = fmpy.read_model_description(str(fmu))
    if md.coSimulation is None or md.modelExchange is not None:
        raise ValueError('Expected CS-only FMU')
    refs = {v.name: v.valueReference for v in md.modelVariables}
    d = json.loads(fixture.read_text())
    h = d['step']
    with tempfile.TemporaryDirectory(prefix='held-input-') as td:
        fmpy.extract(str(fmu), unzipdir=td)
        s = FMU2Slave(guid=md.guid, unzipDirectory=td,
                     modelIdentifier=md.coSimulation.modelIdentifier, instanceName='replay')
        s.instantiate()
        try:
            s.setupExperiment(startTime=0., stopTime=d['stop_time'], tolerance=d['tolerance'])
            s.enterInitializationMode()
            s.setReal([refs['u']], [d['inputs'][0]])
            s.exitInitializationMode()
            rows = [dict(time=0., z=s.getReal([refs['z']])[0])]
            event_time = 0.
            calls = []
            for n, u in enumerate(d['inputs']):
                event_time += h
                point = n*h if clock == 'indexed' else event_time-h
                calls.append(dict(step=n, communication_point=point, communication_point_hex=point.hex(), input=u, input_hex=u.hex()))
                # Valid CS sequence: set input, doStep, then read output.
                s.setReal([refs['u']], [u])
                s.doStep(currentCommunicationPoint=point, communicationStepSize=h)
                rows.append(dict(time=(n+1)*h, z=s.getReal([refs['z']])[0]))
            s.terminate()
        finally:
            s.freeInstance()
    save(output.with_suffix('.calls.json'), calls)
    with output.open('w', newline='') as f:
        w = csv.DictWriter(f, ['time', 'z'], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def assess(path, fixture):
    h, inputs = fixture['step'], fixture['inputs']
    with path.open() as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    if not rows or any(not math.isfinite(r[k]) for r in rows for k in ['time', 'z']):
        raise ValueError('Empty/nonfinite output')
    if any(b['time'] < a['time']-1e-12 for a, b in zip(rows, rows[1:])):
        raise ValueError('Nonmonotone time')
    # Modelica emits pre/post-event rows; use the last (post-event) grid value.
    grid = {round(r['time']/h): r['z'] for r in rows
            if abs(r['time']-round(r['time']/h)*h) < 1e-8}
    if not set(range(len(inputs)+1)).issubset(grid):
        raise ValueError('Incomplete output grid')
    exact = fixture['initial_state']
    errors = [abs(grid[0]-exact)]
    for n, u in enumerate(inputs):
        exact = math.exp(-2*h)*exact + (1-math.exp(-2*h))*u/2
        errors.append(abs(grid[n+1]-exact))
    limit = fixture['acceptance_max_abs']
    return dict(points=len(inputs)+1, max_abs_error=max(errors),
                first_failing_time=next((n*h for n, e in enumerate(errors) if e > limit), None),
                acceptance='PASS' if max(errors) <= limit else 'FAIL', csv_sha256=sha(path)), grid


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--inputs', type=Path, default=PROJECT/'models/held-input-replay.json')
    p.add_argument('--control', type=Path)
    p.add_argument('--repaired', type=Path)
    p.add_argument('--source-fmu', type=Path, help='Rebuild both variants from a fresh StageB.fmu instead of supplying the pair')
    p.add_argument('--install', type=Path, required=True)
    p.add_argument('--modelica-fmi', type=Path, required=True)
    args = p.parse_args()
    if bool(args.source_fmu) == bool(args.control or args.repaired) or (not args.source_fmu and not (args.control and args.repaired)):
        p.error('Supply either --source-fmu or both --control and --repaired')
    root = args.root.resolve()
    root.mkdir(parents=True, exist_ok=False)
    fixture = json.loads(args.inputs.read_text())
    if not fixture['inputs'] or fixture['step'] <= 0 or len(fixture['inputs'])*fixture['step'] > fixture['stop_time']:
        raise ValueError('Invalid fixture interval')
    report = dict(status='RUNNING', fixture_sha256=sha(args.inputs), fixture=fixture, cases=[], commands=[])
    helpers = runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))
    env = os.environ.copy()
    env['OPENMODELICAHOME'] = str(args.install.resolve())
    env['PATH'] = str(args.install.resolve()/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin'

    def execute(argv, cwd, log):
        command = [str(a) for a in argv]
        print(log.name, flush=True)
        with log.open('w') as f:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=180)
        report['commands'].append(dict(argv=command, cwd=str(cwd), log=str(log), exit=result.returncode))
        save(root/'summary.json', report)
        if result.returncode:
            raise RuntimeError(f'Command failed: {log}')

    try:
        if args.source_fmu:
            original = args.source_fmu.resolve()
            if original.stem != 'StageB':
                raise ValueError('Use the StageB.fmu exported by the coupled reference recipe')
            cmake = args.install.resolve()/'bin/cmake'
            patched, metadata = helpers['rebuild_with_input_restart'](original, root, execute, cmake)
            control_dir = root/'control-build'
            unpacked = control_dir/'unpacked'
            unpacked.mkdir(parents=True)
            with zipfile.ZipFile(original) as z:
                z.extractall(unpacked)
            execute([cmake, '-S', unpacked/'sources', '-B', control_dir/'build', '-G', 'Ninja',
                     '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DCMAKE_C_COMPILER=/usr/bin/clang',
                     '-DCMAKE_OSX_ARCHITECTURES=arm64', '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'], control_dir, control_dir/'configure.log')
            execute([cmake, '--build', control_dir/'build', '--parallel', '4', '--target', 'create_fmu'], control_dir, control_dir/'build.log')
            before_sources = {str(f.relative_to(unpacked/'sources')): sha(f) for f in (unpacked/'sources').rglob('*') if f.is_file()}
            patched_sources = root/'runtime-StageB/unpacked/sources'
            after_sources = {str(f.relative_to(patched_sources)): sha(f) for f in patched_sources.rglob('*') if f.is_file()}
            changed_sources = [f for f in sorted(before_sources.keys() | after_sources.keys()) if before_sources.get(f) != after_sources.get(f)]
            if changed_sources != ['fmi-export/fmu2_model_interface.c']:
                raise ValueError('Unexpected source changes in paired builds')
            metadata['source_files_compared'] = len(before_sources)
            metadata['changed_sources'] = changed_sources
            prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
            args.control, args.repaired = root/'control_ARM64.fmu', root/'repaired_ARM64.fmu'
            metadata['control'] = prepare(control_dir/'StageB.fmu', args.control)
            metadata['repaired'] = prepare(patched, args.repaired)
            report['build'] = metadata
        # Each FMPy repetition is a new process. Repeated cases retain identical input bits.
        for variant, fmu in [('control', args.control.resolve()), ('repaired', args.repaired.resolve())]:
            folder = root/variant
            folder.mkdir()
            clocks = {}
            for clock in ['indexed', 'accumulated']:
                grids = []
                for repeat in range(1, 4):
                    output = folder/f'fmpy-{clock}-{repeat}.csv'
                    execute([sys.executable, Path(__file__).resolve(), '--worker', fmu, args.inputs.resolve(), output, clock], folder, folder/f'fmpy-{clock}-{repeat}.log')
                    result, grid = assess(output, fixture)
                    grids.append(grid)
                    report['cases'].append(dict(variant=variant, host='fmpy', clock=clock, repeat=repeat, fmu_sha256=sha(fmu), **result))
                if any(g != grids[0] for g in grids[1:]):
                    raise ValueError('FMPy repetitions differ')
                clocks[clock] = grids[0]
            generated = folder/'ImportedStageB.mo'
            execute([args.modelica_fmi.resolve()/'Resources/Library/darwin64/modelica-fmi', fmu, generated], folder, folder/'import.log')
            original = generated.read_text()
            (folder/'ImportedStageB.mo.original').write_text(original)
            generated.write_text(helpers['fix_initialization'](original))
            inputs = ','.join(repr(v) for v in fixture['inputs'])
            h, count = fixture['step'], len(fixture['inputs'])
            simulation_stop = fixture['stop_time'] + h/8
            (folder/'HeldReplay.mo').write_text(f'''within ;
model HeldReplay
  parameter Real inputs[{count}] = {{{inputs}}};
  discrete Integer n(start=0, fixed=true);
  discrete Real held(start=inputs[1], fixed=true);
  ImportedStageB b(communicationStepSize={h},u_start=inputs[1],tolerance={fixture['tolerance']},stopTime={simulation_stop},logFMICalls=true,logToFile=true,logFile="modelica-fmi-calls.log");
  output Real z=b.z;
equation
  when sample(0,{h}) then
    n=pre(n)+1;
    held=inputs[min(n,{count})];
  end when;
  b.u=held;
end HeldReplay;
''')
            (folder/'build.mos').write_text(f'''loadModel(Modelica,{{"4.0.0"}}); getErrorString();
loadFile("{args.modelica_fmi.resolve()}/package.mo"); getErrorString();
loadFile("ImportedStageB.mo"); loadFile("HeldReplay.mo"); getErrorString();
setCommandLineOptions("--numProcs=4");
buildModel(HeldReplay,startTime=0,stopTime={simulation_stop},numberOfIntervals={count+1},tolerance=1e-10,outputFormat="csv",variableFilter="z"); getErrorString();
''')
            execute([args.install.resolve()/'bin/omc', 'build.mos'], folder, folder/'build.log')
            output = folder/'modelica-fmi.csv'
            execute([folder/'HeldReplay', f'-stepSize={h}', '-r='+str(output)], folder, folder/'modelica-fmi.log')
            result, grid = assess(output, fixture)
            cross = max(abs(grid[n]-clocks['accumulated'][n]) for n in range(count+1))
            indexed_cross = max(abs(grid[n]-clocks['indexed'][n]) for n in range(count+1))
            report['cases'].append(dict(variant=variant, host='modelica-fmi', fmu_sha256=sha(fmu), clock='accumulated', cross_host_same_clock_max_abs=cross, cross_host_indexed_clock_max_abs=indexed_cross, **result))
        # A successful reproduction deliberately includes numerical FAIL controls.
        if any(c['acceptance'] != ('FAIL' if c['variant']=='control' and c['clock']=='indexed' else 'PASS') for c in report['cases']):
            raise ValueError('Expected indexed-clock control failures; accumulated-clock controls and both repaired clocks must pass')
        if any(c.get('cross_host_same_clock_max_abs',0) > 1e-12 for c in report['cases']):
            raise ValueError('Hosts disagree with matched clock arithmetic')
        report['status'] = 'PASS'
        report['meaning'] = 'Differential reproduction passed; unmodified indexed-clock numerical controls failed as expected; accumulated-clock controls passed.'
    except Exception as e:
        report.update(status='FAIL', error=str(e))
        raise
    finally:
        save(root/'summary.json', report)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(*map(Path, sys.argv[2:5]), sys.argv[5])
    else:
        main()
