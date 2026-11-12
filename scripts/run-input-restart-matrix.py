#!/usr/bin/env python3
"""Bounded CVODE changed-real-input restart regression; fresh FMUs only."""
import argparse
from collections import Counter
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import zipfile

PROJECT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def cases_for(spec, family, tolerance):
    f = spec['families'][family]
    for h, clock, phase, schedule, x0 in itertools.product(
            f['steps'], spec['clocks'], spec['phases'], f['schedules'], f['initial_states']):
        yield dict(id=f'{family}-t{tolerance:g}-h{h:g}-{clock}-{phase}-{schedule}-x{x0:g}',
                   family=family, tolerance=tolerance, h=h, clock=clock,
                   phase=phase, schedule=schedule, initial_state=x0)


def input_values(case, fixture, count):
    schedule = case['schedule']
    if schedule in ['replay', 'replay-duplicate']:
        values = fixture['inputs']
    elif schedule == 'steps':
        values = [1. if n < 33 else (-.5 if n < 66 else .75) for n in range(count)]
    else:
        values = [.75]*count
    if len(values) != count:
        raise ValueError('Input fixture length mismatch')
    return values


def worker(fmu, spec_path, fixture_path, family, tolerance, output):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    spec = json.loads(spec_path.read_text())
    fixture = json.loads(fixture_path.read_text())
    issues = validate_fmu(str(fmu))
    if issues:
        raise ValueError(issues)
    md = fmpy.read_model_description(str(fmu))
    if md.coSimulation is None or md.modelExchange is not None:
        raise ValueError('Expected CS-only FMU')
    if float(md.defaultExperiment.tolerance) != tolerance:
        raise ValueError('Exported tolerance differs from matrix')
    refs = {v.name: v.valueReference for v in md.modelVariables}
    configuration = spec['families'][family]
    rate, gain = configuration['rate'], configuration['direct_gain']
    state = configuration['state_variable']
    signals = [state] + (['y'] if gain else [])
    count, limit = spec['intervals'], spec['acceptance_max_abs']
    report = dict(fmu_sha256=sha(fmu), fmpy_version=fmpy.__version__, python=sys.version,
                  machine=platform.machine(), exported_tolerance=float(md.defaultExperiment.tolerance),
                  instance_policy='Fresh FMU instance per case, one extraction and process per variant/export.', cases=[])
    with tempfile.TemporaryDirectory(prefix='input-restart-matrix-') as td:
        fmpy.extract(str(fmu), unzipdir=td)
        for case in cases_for(spec, family, tolerance):
            print('CASE ' + case['id'], flush=True)
            values = input_values(case, fixture, count)
            record = dict(case, setter_calls=0)
            slave = FMU2Slave(guid=md.guid, unzipDirectory=td,
                             modelIdentifier=md.coSimulation.modelIdentifier, instanceName='matrix')
            slave.instantiate()
            try:
                h, x0 = case['h'], case['initial_state']
                slave.setupExperiment(startTime=0., stopTime=max(5., 100*h), tolerance=tolerance)
                if family == 'probe':
                    slave.setReal([refs['x0']], [x0])
                def set_input(value):
                    slave.setReal([refs['u']], [value])
                    record['setter_calls'] += 1
                if case['phase'] == 'before':
                    set_input(values[0])
                slave.enterInitializationMode()
                if case['phase'] == 'during':
                    set_input(values[0])
                slave.exitInitializationMode()
                initial_u = configuration['default_input'] if case['phase'] == 'first-step' else values[0]
                # No Step Mode setter precedes this initialization observation.
                initial = slave.getReal([refs[s] for s in signals])
                rows = [dict(time=0., u=initial_u, **dict(zip(signals, initial)))]
                expected = [x0] + ([x0+gain*initial_u] if gain else [])
                initial_error = max(abs(a-b) for a, b in zip(initial, expected))
                exact, event_time = x0, 0.
                errors = [initial_error]
                calls = []
                for n, u in enumerate(values):
                    event_time += h
                    point = n*h if case['clock'] == 'indexed' else event_time-h
                    calls.append([point.hex(), float(u).hex()])
                    if case['schedule'] == 'restore-constant':
                        set_input(u+.5)
                        set_input(u)
                    elif case['schedule'] != 'constant-once' or n == 0:
                        set_input(u)
                        if case['schedule'] == 'replay-duplicate':
                            set_input(u)
                    # Observe outputs only after doStep, never directly after a Step Mode setter.
                    slave.doStep(currentCommunicationPoint=point, communicationStepSize=h)
                    observed = slave.getReal([refs[s] for s in signals])
                    rows.append(dict(time=(n+1)*h, u=u, **dict(zip(signals, observed))))
                    exact = math.exp(-rate*h)*exact + (1-math.exp(-rate*h))*u/rate
                    expected = [exact] + ([exact+gain*u] if gain else [])
                    errors.append(max(abs(a-b) for a, b in zip(observed, expected)))
                slave.terminate()
            finally:
                slave.freeInstance()
            finite = all(math.isfinite(v) for row in rows for v in row.values())
            if not finite:
                raise ValueError('Nonfinite trajectory: '+case['id'])
            csv_path = output.parent/(case['id']+'.csv')
            with csv_path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)
            record.update(csv=csv_path.name, csv_sha256=sha(csv_path), points=len(rows), finite=finite,
                          initial_max_abs=initial_error, max_abs_error=max(errors),
                          first_failing_time=next((n*h for n, error in enumerate(errors) if error > limit), None),
                          acceptance='PASS' if max(errors) <= limit else 'FAIL',
                          input_clock_sha256=hashlib.sha256(json.dumps(calls).encode()).hexdigest())
            report['cases'].append(record)
            save(output, report)


def evaluate(cases, spec, root, baseline):
    comparisons = []
    lookup = {(c['variant'], c['id']): c for c in cases}
    def compare(label, a, b):
        comparisons.append(dict(check=label, first=a['variant']+'/'+a['id'], second=b['variant']+'/'+b['id'],
                                identical=a['csv_sha256'] == b['csv_sha256']))
    for case in cases:
        if case['family'] != 'stage-b':
            continue
        if case['schedule'] in ['constant-once', 'replay']:
            alternative = 'constant-repeat' if case['schedule'] == 'constant-once' else 'replay-duplicate'
            other_id = case['id'].replace('-'+case['schedule']+'-', '-'+alternative+'-')
            compare('redundant-setter', case, lookup[(case['variant'], other_id)])
        if case['variant'] == 'control' and case['schedule'] in ['constant-once', 'constant-repeat']:
            compare('unchanged-input-control-vs-repair', case, lookup[('repaired', case['id'])])
    pinned_id = 'stage-b-t1e-12-h0.05-indexed-during-replay-x0.5'
    pinned = lookup[('control', pinned_id)]
    with (root/pinned['csv']).open() as stream:
        rows = list(csv.DictReader(stream))
    # Match the two-column frozen artifact exactly, ignoring added held-input metadata.
    frozen = 'time,z\n'+''.join(row['time']+','+row['z']+'\n' for row in rows)
    baseline_equal = frozen.encode() == baseline.read_bytes()
    by_variant = {}
    for variant in ['control', 'repaired']:
        selected = [c for c in cases if c['variant'] == variant]
        worst = max(selected, key=lambda c: c['max_abs_error'])
        by_variant[variant] = dict(cases=len(selected), passed=sum(c['acceptance']=='PASS' for c in selected),
                                  failed_ids=[c['id'] for c in selected if c['acceptance']=='FAIL'],
                                  worst_max_abs=worst['max_abs_error'], worst_case=worst['id'],
                                  worst_initial=max(c['initial_max_abs'] for c in selected))
    checks = dict(expected_case_count=len(cases) == spec['expected_cases'],
                  unique_cases=len(lookup) == len(cases),
                  all_repaired_pass=by_variant['repaired']['passed'] == by_variant['repaired']['cases'],
                  all_initializations_pass=all(c['initial_max_abs'] <= spec['acceptance_max_abs'] for c in cases),
                  all_grids_complete=all(c['points']==spec['intervals']+1 for c in cases),
                  pinned_control_fails=pinned['acceptance']=='FAIL',
                  pinned_repair_passes=lookup[('repaired', pinned_id)]['acceptance']=='PASS',
                  frozen_control_byte_identical=baseline_equal,
                  redundant_and_unchanged_inputs_identical=all(c['identical'] for c in comparisons))
    return dict(checks=checks, variants=by_variant, identity_comparisons=comparisons,
                historical_control_sha256=sha(baseline), projected_control_sha256=hashlib.sha256(frozen.encode()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['root', 'install', 'libraries']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--spec', type=Path, default=PROJECT/'research/INPUT-RESTART-MATRIX.json')
    parser.add_argument('--fixture', type=Path, default=PROJECT/'models/held-input-replay.json')
    parser.add_argument('--baseline', type=Path, default=PROJECT/'results/gui-science-20261109/control-fmpy-indexed.csv')
    parser.add_argument('--tiny-initial-step', action='store_true', help='Opt-in FMU-local tiny startup experiment')
    parser.add_argument('--elapsed-clock', action='store_true', help='Opt-in roots-disabled FMI clock experiment')
    args = parser.parse_args()
    if args.elapsed_clock and args.tiny_initial_step:
        parser.error('Choose one experimental clock policy')
    root, prefix = args.root.resolve(), args.install.resolve()
    if root.exists() or root.is_relative_to(PROJECT) or root.is_relative_to(prefix) or 'Dropbox' in root.parts:
        parser.error('Use a fresh output directory outside the repository, installation and synced storage')
    spec = json.loads(args.spec.read_text())
    fixture = json.loads(args.fixture.read_text())
    if sha(args.fixture) != spec['fixture_sha256'] or len(fixture['inputs']) != spec['intervals']:
        raise ValueError('Frozen fixture mismatch')
    if not args.baseline.is_file():
        raise ValueError('Missing frozen control CSV')
    root.mkdir(parents=True)
    env = dict(os.environ, OPENMODELICAHOME=str(prefix), OPENMODELICALIBRARY=str(args.libraries.resolve()),
               PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',
               DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer', CMAKE_GENERATOR='Ninja', PYTHONDONTWRITEBYTECODE='1')
    protected = {str(p): sha(p) for p in [prefix/'bin/omc', prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a']}
    report = dict(status='RUNNING', spec_sha256=sha(args.spec), fixture_sha256=sha(args.fixture),
                  runner_sha256=sha(Path(__file__)), commands=[], builds=[], groups=[], protected_before=protected)
    all_cases = []
    def execute(argv, cwd, log):
        command = list(map(str, argv))
        print(str(log.relative_to(root)), flush=True)
        with log.open('w') as stream:
            process = subprocess.run(command, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=600)
        report['commands'].append(dict(argv=command, cwd=str(cwd), log=str(log.relative_to(root)), exit=process.returncode))
        save(root/'summary.json', report)
        if process.returncode:
            raise RuntimeError('Command failed: '+str(log))
    try:
        helper = runpy.run_path(str(PROJECT/'scripts/run-coupled-cs.py'))['rebuild_with_input_restart']
        prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        cmake = prefix/'bin/cmake'
        for family, configuration in spec['families'].items():
            for tolerance in configuration['tolerances']:
                folder = root/f'{family}-t{tolerance:g}'
                export = folder/'export'
                export.mkdir(parents=True)
                model = PROJECT/configuration['model']
                source = model.read_text()
                if family == 'stage-b':
                    if source.count('Tolerance=1e-12') != 2:
                        raise ValueError('Unexpected StageB model annotation')
                    source = source.replace('Tolerance=1e-12', f'Tolerance={tolerance:g}')
                generated = export/model.name
                generated.write_text(source)
                name = configuration['export_name']
                (export/'export.mos').write_text(f'''loadFile("{model.name}"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU({configuration['model_class']},version="2.0",fmuType="cs",fileNamePrefix="{name}",platforms={{"static"}}); getErrorString();
''')
                execute([prefix/'bin/omc', 'export.mos'], export, export/'export.log')
                original = export/(name+'.fmu')
                repaired, metadata = helper(original, folder, execute, cmake, tiny_initial_step=args.tiny_initial_step, elapsed_clock=args.elapsed_clock)
                metadata.update(family=family, tolerance=tolerance, model_sha256=sha(model),
                                generated_model_sha256=sha(generated), scope='Only this freshly exported FMU; no installed runtime change.')
                control = folder/'control-build'
                unpacked = control/'unpacked'
                unpacked.mkdir(parents=True)
                with zipfile.ZipFile(original) as archive:
                    archive.extractall(unpacked)
                execute([cmake, '-S', unpacked/'sources', '-B', control/'build', '-G', 'Ninja',
                         '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DCMAKE_C_COMPILER=/usr/bin/clang',
                         '-DCMAKE_OSX_ARCHITECTURES=arm64', '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'], control, control/'configure.log')
                execute([cmake, '--build', control/'build', '--parallel', '4', '--target', 'create_fmu'], control, control/'build.log')
                def sources(directory):
                    return {str(p.relative_to(directory)):sha(p) for p in directory.rglob('*') if p.is_file()}
                before = sources(unpacked/'sources')
                after = sources(folder/('runtime-'+name)/'unpacked/sources')
                changed = [key for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)]
                if changed != ['fmi-export/fmu2_model_interface.c'] + (['simulation/solver/cvode_solver.c','simulation/solver/cvode_solver.h'] if args.elapsed_clock else ['simulation/solver/cvode_solver.c'] if args.tiny_initial_step else []):
                    raise ValueError('Unexpected paired source differences')
                metadata.update(source_files_compared=len(before), changed_sources=changed)
                report['builds'].append(metadata)
                for variant, fmu in [('control', control/(name+'.fmu')), ('repaired', repaired)]:
                    out = folder/variant
                    out.mkdir()
                    compatible = out/(name+'_ARM64.fmu')
                    metadata[variant] = prepare(fmu, compatible)
                    execute([sys.executable, Path(__file__).resolve(), '--worker', compatible,
                             args.spec.resolve(), args.fixture.resolve(), family, str(tolerance), out/'cases.json'], out, out/'worker.log')
                    data = json.loads((out/'cases.json').read_text())
                    tolerances = [float(t) for t in re.findall(r'CVODE Using relative error tolerance ([\deE+.-]+)', (out/'worker.log').read_text())]
                    if len(tolerances) != len(data['cases']) or any(t != tolerance for t in tolerances):
                        raise ValueError('Effective CVODE tolerance/count mismatch')
                    report['groups'].append(dict(family=family, tolerance=tolerance, variant=variant,
                        cases=len(data['cases']), effective_tolerance_counts=dict(Counter(map(str, tolerances))),
                        fmpy_version=data['fmpy_version'], python=data['python'], machine=data['machine'],
                        instance_policy=data['instance_policy'], exported_tolerance=data['exported_tolerance']))
                    for case in data['cases']:
                        all_cases.append(dict(case, variant=variant, csv=str((out/case['csv']).relative_to(root)), fmu_sha256=data['fmu_sha256']))
                    save(root/'cases.json', all_cases)
        report.update(evaluate(all_cases, spec, root, args.baseline))
        report['status'] = 'PASS' if all(report['checks'].values()) else 'FAIL_MATRIX_CHECKS'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        report['protected_after'] = {p:sha(Path(p)) for p in protected}
        report['protected_unchanged'] = report['protected_after'] == protected
        report['spec_unchanged'] = sha(args.spec) == report['spec_sha256']
        report['fixture_unchanged'] = sha(args.fixture) == report['fixture_sha256']
        if not all(report[k] for k in ['protected_unchanged', 'spec_unchanged', 'fixture_unchanged']):
            report['status'] = 'FAIL_PROTECTED_INPUT_CHANGED'
        save(root/'summary.json', report)
        print(json.dumps({k:report[k] for k in ['status', 'variants', 'checks'] if k in report}, indent=2), flush=True)
    return report['status'] != 'PASS'


if __name__ == '__main__':
    if len(sys.argv) == 8 and sys.argv[1] == '--worker':
        worker(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5], float(sys.argv[6]), Path(sys.argv[7]))
    else:
        sys.exit(main())
