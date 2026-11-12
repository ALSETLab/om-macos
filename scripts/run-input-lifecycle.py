#!/usr/bin/env python3
"""Review the unsigned input guard and exercise multiple-input/reset lifecycles."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
NAME = 'MultiInputLifecycleCS'
OLD = 'mapInputReference2InputNumber(vr[i]) >= 0'
NEW = 'mapInputReference2InputNumber(vr[i]) != (fmi2ValueReference)-1'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inputs(schedule, fixture, count):
    values = []
    for n, frozen in enumerate(fixture['inputs'][:count]):
        if schedule == 'u-only':
            u, v = frozen, .125
        elif schedule == 'v-only':
            u, v = 1., frozen/2
        elif schedule == 'both':
            u, v = frozen, .125 if (n//11)%2 == 0 else -.25
        elif schedule == 'compensated':
            u, v = frozen, (1-frozen)/2
        else:
            raise ValueError(schedule)
        values.append((u, v))
    return values


def worker_context(fmu, spec_path, fixture_path):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    require(not validate_fmu(str(fmu)), 'FMU validation failed')
    md = fmpy.read_model_description(str(fmu))
    require(md.coSimulation is not None and md.modelExchange is None, 'Expected CS-only FMU')
    spec = json.loads(spec_path.read_text())
    require(float(md.defaultExperiment.tolerance) == spec['tolerance'], 'Exported tolerance mismatch')
    variables = {v.name:v for v in md.modelVariables}
    for name in ['x0', 'rate', 'gain']:
        require(variables[name].causality == 'parameter' and variables[name].variability == 'fixed',
                'Expected fixed parameter metadata: '+name)
    for name in ['u', 'v']:
        require(variables[name].causality == 'input' and variables[name].type == 'Real', 'Expected real input')
    refs = {name:v.valueReference for name, v in variables.items()}
    fixture = json.loads(fixture_path.read_text())
    def factory(directory):
        slave = FMU2Slave(guid=md.guid, unzipDirectory=directory,
                         modelIdentifier=md.coSimulation.modelIdentifier, instanceName='lifecycle')
        slave.instantiate()
        return slave
    metadata = dict(fmpy_version=fmpy.__version__, python=sys.version, fmu_sha256=sha(fmu),
                    variables=[dict(name=v.name, reference=v.valueReference, type=v.type,
                                    causality=v.causality, variability=v.variability) for v in md.modelVariables])
    return fmpy, spec, fixture, refs, factory, metadata


def set_inputs(slave, refs, values, dispatch):
    names = ['u', 'v'] if dispatch.endswith('uv') else ['v', 'u']
    mapping = dict(zip(['u', 'v'], values))
    if dispatch.startswith('batch'):
        slave.setReal([refs[n] for n in names], [mapping[n] for n in names])
    else:
        for name in names:
            slave.setReal([refs[name]], [mapping[name]])


def trajectory(slave, refs, spec, fixture, profile, clock, schedule, dispatch, path,
               start=0., assign_initial_inputs=True, count=None):
    count = spec['intervals'] if count is None else count
    h = spec['step']
    values = inputs(schedule, fixture, count)
    slave.setupExperiment(startTime=start, stopTime=start+7., tolerance=spec['tolerance'])
    names = ['x0', 'rate', 'gain']
    if profile['phase'] == 'before':
        slave.setReal([refs[n] for n in names], [profile[n] for n in names])
    slave.enterInitializationMode()
    if profile['phase'] == 'during':
        slave.setReal([refs[n] for n in names], [profile[n] for n in names])
    if assign_initial_inputs:
        set_inputs(slave, refs, values[0], dispatch)
    slave.exitInitializationMode()
    observed = slave.getReal([refs[n] for n in ['x', 'y', 'u', 'v']+names])
    initial_u, initial_v = values[0] if assign_initial_inputs else (1., .125)
    expected = [profile['x0'], profile['x0']+profile['gain']*(initial_u-initial_v), initial_u, initial_v]
    require(observed[4:] == [profile[n] for n in names], 'Initialization parameter values differ')
    initial_error = max(abs(a-b) for a, b in zip(observed[:4], expected))
    rows = [dict(time=start, u=observed[2], v=observed[3], x=observed[0], y=observed[1])]
    errors = [initial_error]
    exact, event_time = profile['x0'], start
    decay = math.exp(-profile['rate']*h)
    for n, (u, v) in enumerate(values):
        event_time += h
        point = start+n*h if clock == 'indexed' else event_time-h
        set_inputs(slave, refs, (u, v), dispatch)
        slave.doStep(currentCommunicationPoint=point, communicationStepSize=h)
        x, y = slave.getReal([refs['x'], refs['y']])
        rows.append(dict(time=start+(n+1)*h, u=u, v=v, x=x, y=y))
        exact = decay*exact + (1-decay)*(u+2*v)/profile['rate']
        errors.append(max(abs(x-exact), abs(y-(exact+profile['gain']*(u-v)))))
    require(all(math.isfinite(v) for row in rows for v in row.values()), 'Nonfinite trajectory')
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return dict(csv=path.name, csv_sha256=sha(path), points=len(rows), profile=profile, clock=clock,
                schedule=schedule, dispatch=dispatch, start=start, h=h, initial_max_abs=initial_error,
                max_abs_error=max(errors), acceptance='PASS' if max(errors)<=spec['acceptance_max_abs'] else 'FAIL')


def multi_worker(fmu, spec_path, fixture_path, output, variant):
    fmpy, spec, fixture, refs, factory, metadata = worker_context(fmu, spec_path, fixture_path)
    report = dict(status='RUNNING', variant=variant, metadata=metadata, cases=[])
    try:
        with tempfile.TemporaryDirectory(prefix='multi-input-') as directory:
            fmpy.extract(str(fmu), unzipdir=directory)
            for profile_name, schedule, dispatch, clock in itertools.product(
                    spec['profiles'], spec['schedules'], spec['dispatch'], spec['clocks']):
                case_id = f'{profile_name}-{schedule}-{dispatch}-{clock}'
                print('CASE '+case_id, flush=True)
                slave = factory(directory)
                try:
                    result = trajectory(slave, refs, spec, fixture, spec['profiles'][profile_name],
                                        clock, schedule, dispatch, output.parent/(case_id+'.csv'))
                    slave.terminate()
                finally:
                    slave.freeInstance()
                report['cases'].append(dict(id=case_id, profile_name=profile_name, **result))
                save(output, report)
        report['status'] = 'COMPLETED'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        save(output, report)


def reset_worker(fmu, spec_path, fixture_path, output, variant, origin, clock):
    fmpy, spec, fixture, refs, factory, metadata = worker_context(fmu, spec_path, fixture_path)
    report = dict(status='RUNNING', variant=variant, origin=origin, clock=clock, metadata=metadata,
                  phase='start', cases=[], comparisons=[])
    def phase(value):
        print('PHASE '+value, flush=True)
        report['phase'] = value
        save(output, report)
    def run(slave, label, profile, start, assign):
        result = trajectory(slave, refs, spec, fixture, profile, clock, 'both', 'batch-uv',
                            output.parent/(label+'.csv'), start=start, assign_initial_inputs=assign)
        report['cases'].append(dict(id=label, **result))
        save(output, report)
    try:
        with tempfile.TemporaryDirectory(prefix='reset-input-') as directory:
            fmpy.extract(str(fmu), unzipdir=directory)
            phase('instantiate-primary')
            slave = factory(directory)
            try:
                phase('prepare-'+origin)
                if origin in ['instantiated', 'initialization']:
                    slave.setupExperiment(startTime=0., stopTime=7., tolerance=spec['tolerance'])
                    if origin == 'initialization':
                        slave.enterInitializationMode()
                    slave.setReal([refs[n] for n in ['x0', 'rate', 'gain', 'u', 'v']], [-2., 3., .75, 2.25, -.75])
                else:
                    report['primer'] = trajectory(slave, refs, spec, fixture, spec['profiles']['during'],
                        clock, 'both', 'batch-uv', output.parent/'primer.csv', count=5)
                    if origin == 'terminated':
                        slave.terminate()
                    else:
                        # Reset while an input change is pending, without a forbidden output read.
                        set_inputs(slave, refs, (2.25, -.75), 'batch-uv')
                phase('reset-defaults')
                slave.reset()
                phase('run-reset-defaults')
                run(slave, 'reset-defaults', spec['profiles']['default'], 0., False)
                phase('reset-shifted')
                slave.reset()
                phase('run-reset-shifted')
                run(slave, 'reset-shifted', spec['profiles']['before'], 1.25, True)
                slave.terminate()
            finally:
                phase('free-primary')
                slave.freeInstance()
            # Sequential fresh instances; no overlapping FMU lifetimes.
            for label, profile, start, assign in [('fresh-defaults', spec['profiles']['default'], 0., False),
                                                  ('fresh-shifted', spec['profiles']['before'], 1.25, True)]:
                phase(label)
                fresh = factory(directory)
                try:
                    run(fresh, label, profile, start, assign)
                    fresh.terminate()
                finally:
                    fresh.freeInstance()
            records = {c['id']:c for c in report['cases']}
            for suffix in ['defaults', 'shifted']:
                report['comparisons'].append(dict(first='reset-'+suffix, second='fresh-'+suffix,
                    identical=records['reset-'+suffix]['csv_sha256']==records['fresh-'+suffix]['csv_sha256']))
        report['status'] = 'COMPLETED'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        save(output, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['root', 'install', 'libraries']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--spec', type=Path, default=PROJECT/'research/INPUT-LIFECYCLE-MATRIX.json')
    parser.add_argument('--fixture', type=Path, default=PROJECT/'models/held-input-replay.json')
    parser.add_argument('--tiny-initial-step', action='store_true', help='Opt-in FMU-local tiny startup experiment')
    parser.add_argument('--elapsed-clock', action='store_true', help='Opt-in roots-disabled FMI clock experiment')
    args = parser.parse_args()
    if args.elapsed_clock and args.tiny_initial_step:
        parser.error('Choose one experimental clock policy')
    root, prefix = args.root.resolve(), args.install.resolve()
    require(not root.exists() and not root.is_relative_to(PROJECT) and not root.is_relative_to(prefix)
            and 'Dropbox' not in root.parts, 'Use a fresh external unsynchronized output directory')
    root.mkdir(parents=True)
    spec = json.loads(args.spec.read_text())
    model = PROJECT/'models'/f'{NAME}.mo'
    helper_path = PROJECT/'scripts/run-coupled-cs.py'
    protected = {str(p):sha(p) for p in [prefix/'bin/omc', prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a']}
    report = dict(status='RUNNING', commands=[], multi=[], reset=[], protected_before=protected,
        spec_sha256=sha(args.spec), fixture_sha256=sha(args.fixture), model_sha256=sha(model),
        runner_sha256=sha(Path(__file__)), helper_sha256=sha(helper_path))
    env = dict(os.environ, OPENMODELICAHOME=str(prefix), OPENMODELICALIBRARY=str(args.libraries.resolve()),
               PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',
               DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer', CMAKE_GENERATOR='Ninja', PYTHONDONTWRITEBYTECODE='1')
    def execute(argv, cwd, log, tolerate=False):
        print(str(log.relative_to(root)), flush=True)
        with log.open('w') as stream:
            try:
                result = subprocess.run(list(map(str, argv)), cwd=cwd, env=env, stdout=stream,
                                        stderr=subprocess.STDOUT, timeout=600)
                status = result.returncode
            except subprocess.TimeoutExpired:
                status = 'TIMEOUT'
        report['commands'].append(dict(argv=list(map(str, argv)), log=str(log.relative_to(root)), exit=status))
        save(root/'summary.json', report)
        if status != 0 and not tolerate:
            raise RuntimeError('Command failed: '+str(log))
        return status
    try:
        export = root/'export'
        export.mkdir()
        shutil.copy2(model, export/model.name)
        (export/'export.mos').write_text(f'''loadFile("{model.name}"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU({NAME},version="2.0",fmuType="cs",fileNamePrefix="{NAME}",platforms={{"static"}}); getErrorString();
''')
        execute([prefix/'bin/omc', 'export.mos'], export, export/'export.log')
        original = export/(NAME+'.fmu')
        cmake = prefix/'bin/cmake'
        helper = runpy.run_path(str(helper_path))['rebuild_with_input_restart']
        corrected, repair = helper(original, root, execute, cmake, tiny_initial_step=args.tiny_initial_step, elapsed_clock=args.elapsed_clock)
        corrected_sources = root/('runtime-'+NAME)/'unpacked/sources'
        interface = corrected_sources/'fmi-export/fmu2_model_interface.c'
        require(interface.read_text().count(NEW) == 1 and OLD not in interface.read_text(), 'Unexpected corrected guard')
        artifacts = {'corrected':corrected}
        sources = {'corrected':corrected_sources}
        for variant in ['control', 'legacy']:
            folder = root/(variant+'-build')
            unpacked = folder/'unpacked'
            unpacked.mkdir(parents=True)
            with zipfile.ZipFile(original) as archive:
                archive.extractall(unpacked)
            if variant == 'legacy':
                (unpacked/'sources/fmi-export/fmu2_model_interface.c').write_text(interface.read_text().replace(NEW, OLD))
            execute([cmake, '-S', unpacked/'sources', '-B', folder/'build', '-G', 'Ninja',
                     '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DCMAKE_C_COMPILER=/usr/bin/clang',
                     '-DCMAKE_OSX_ARCHITECTURES=arm64', '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'], folder, folder/'configure.log')
            execute([cmake, '--build', folder/'build', '--parallel', '4', '--target', 'create_fmu'], folder, folder/'build.log')
            artifacts[variant], sources[variant] = folder/(NAME+'.fmu'), unpacked/'sources'
        hashes = {variant:{str(p.relative_to(source)):sha(p) for p in source.rglob('*') if p.is_file()}
                  for variant, source in sources.items()}
        pairs = []
        for first, second in [('control', 'legacy'), ('control', 'corrected'), ('legacy', 'corrected')]:
            changed = [p for p in sorted(hashes[first].keys() | hashes[second].keys()) if hashes[first].get(p)!=hashes[second].get(p)]
            expected = ['fmi-export/fmu2_model_interface.c'] + ((['simulation/solver/cvode_solver.c','simulation/solver/cvode_solver.h'] if args.elapsed_clock else ['simulation/solver/cvode_solver.c'] if args.tiny_initial_step else []) if 'corrected' in [first, second] else [])
            require(changed == expected, 'Unexpected paired source changes')
            pairs.append(dict(first=first, second=second, files=len(hashes[first]), changed=changed))
        report.update(repair=repair, source_pairs=pairs)
        # Compile the real generated mapper and FMI typedef, without invalid FMI setter calls.
        import xml.etree.ElementTree as ET
        xml = ET.parse(root/'control-build/unpacked/modelDescription.xml').getroot()
        real_variables = [v for v in xml.find('ModelVariables') if v.find('Real') is not None]
        references = sorted({int(v.attrib['valueReference']) for v in real_variables})
        expected_inputs = {int(v.attrib['valueReference']) for v in real_variables if v.get('causality')=='input'}
        generated = (sources['control']/(NAME+'_FMU.c')).read_text()
        function = re.search(r'fmi2ValueReference mapInputReference2InputNumber\(.*?\n\}', generated, re.S).group()
        probe = root/'guard-probe'
        probe.mkdir()
        (probe/'probe.c').write_text('/* Mapper extracted from the generated OpenModelica FMU; see source hashes. */\n#include <stdio.h>\n#include "fmi2TypesPlatform.h"\n'+function+'\nint main(void) {\n'+
            '\n'.join(f'  printf("%u %u %d %d\\n", {vr}u, mapInputReference2InputNumber({vr}u), mapInputReference2InputNumber({vr}u)>=0, mapInputReference2InputNumber({vr}u)!=(fmi2ValueReference)-1);' for vr in references)+'\n  return 0;\n}\n')
        execute(['/usr/bin/clang', '-std=c99', '-arch', 'arm64', '-Wtype-limits', '-I', sources['control']/'fmi',
                 probe/'probe.c', '-o', probe/'probe'], probe, probe/'compile.log')
        execute([probe/'probe'], probe, probe/'output.txt')
        rows = [dict(zip(['reference', 'mapped_index', 'legacy_accepts', 'corrected_accepts'], map(int, line.split())))
                for line in (probe/'output.txt').read_text().splitlines()]
        require(len(rows)==len(references), 'Guard probe incomplete')
        require(all(bool(row['corrected_accepts'])==(row['reference'] in expected_inputs) for row in rows), 'Corrected guard scope mismatch')
        require(all(row['legacy_accepts'] for row in rows) and len(rows)>len(expected_inputs), 'Expected unsigned overmatch missing')
        report['guard_probe'] = dict(status='PASS', rows=rows, input_references=sorted(expected_inputs),
            source_sha256=sha(sources['control']/(NAME+'_FMU.c')), header_sha256=sha(sources['control']/'fmi/fmi2TypesPlatform.h'),
            probe_source_sha256=sha(probe/'probe.c'), legacy_noninputs_accepted=len(rows)-len(expected_inputs))
        prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        report['fmus'] = {}
        for variant in spec['variants']:
            folder = root/variant
            folder.mkdir()
            fmu = folder/(NAME+'_ARM64.fmu')
            report['fmus'][variant] = prepare(artifacts[variant], fmu)
            out = folder/'multi'
            out.mkdir()
            code = execute([sys.executable, Path(__file__).resolve(), '--worker', 'multi', fmu,
                            args.spec.resolve(), args.fixture.resolve(), out/'cases.json', variant], out, out/'worker.log', True)
            if (out/'cases.json').exists():
                data = json.loads((out/'cases.json').read_text())
                report['multi'].append(dict(variant=variant, exit=code, **{k:v for k,v in data.items() if k!='variant'}))
            else:
                report['multi'].append(dict(variant=variant, exit=code, status='MISSING_REPORT', cases=[]))
            for origin, clock in itertools.product(spec['reset_origins'], spec['clocks']):
                reset_dir = folder/(origin+'-'+clock)
                reset_dir.mkdir()
                code = execute([sys.executable, Path(__file__).resolve(), '--worker', 'reset', fmu,
                    args.spec.resolve(), args.fixture.resolve(), reset_dir/'cases.json', variant, origin, clock], reset_dir, reset_dir/'worker.log', True)
                data = json.loads((reset_dir/'cases.json').read_text()) if (reset_dir/'cases.json').exists() else dict(status='MISSING_REPORT', cases=[], comparisons=[])
                report['reset'].append(dict(**data, worker_exit=code, folder=str(reset_dir.relative_to(root))))
        comparisons = []
        lookup = {(group['variant'], case['id']):case for group in report['multi'] for case in group['cases']}
        for (variant, name), case in lookup.items():
            if case['dispatch']=='batch-uv':
                for dispatch in ['batch-vu', 'separate-uv', 'separate-vu']:
                    other = lookup.get((variant, name.replace('batch-uv', dispatch)))
                    comparisons.append(dict(kind='input-order', variant=variant, first=name, second=name.replace('batch-uv', dispatch),
                                            identical=other is not None and case['csv_sha256']==other['csv_sha256']))
            if variant == 'legacy':
                other = lookup.get(('corrected', name))
                comparisons.append(dict(kind='legacy-corrected', first=name, identical=other is not None and case['csv_sha256']==other['csv_sha256']))
        all_cases = [dict(c, variant=g['variant']) for g in report['multi'] for c in g['cases']]
        reset_cases = [dict(c, variant=g.get('variant')) for g in report['reset'] for c in g['cases']]
        checks = dict(multi_count=len(all_cases)==288, reset_workers=len(report['reset'])==24,
            reset_trajectory_count=len(reset_cases)==96,
            all_workers_complete=all(g['status']=='COMPLETED' for g in report['multi']+report['reset']),
            all_corrected_numerical_pass=all(c['acceptance']=='PASS' for c in all_cases+reset_cases if c['variant']=='corrected'),
            all_initial_observations_pass=all(c['initial_max_abs']<=spec['acceptance_max_abs'] for c in all_cases+reset_cases),
            input_order_count=sum(c['kind']=='input-order' for c in comparisons)==216,
            legacy_corrected_count=sum(c['kind']=='legacy-corrected' for c in comparisons)==96,
            required_input_order_and_variant_identities=all(c['identical'] for c in comparisons if not args.elapsed_clock or c['kind']=='input-order'),
            reset_comparison_count=sum(len(g['comparisons']) for g in report['reset'])==48,
            reset_fresh_identities=all(c['identical'] for g in report['reset'] for c in g['comparisons']))
        report.update(checks=checks, identity_comparisons=comparisons,
            numerical={variant:dict(cases=len(selected), passed=sum(c['acceptance']=='PASS' for c in selected),
                       max_abs=max((c['max_abs_error'] for c in selected), default=None))
                for variant in spec['variants']
                for selected in [[c for c in all_cases+reset_cases if c['variant']==variant]]})
        report['status'] = 'PASS' if all(checks.values()) else 'COMPLETED_WITH_FINDINGS'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        report['protected_after'] = {p:sha(Path(p)) for p in protected}
        report['protected_unchanged'] = protected==report['protected_after']
        if not report['protected_unchanged']:
            report['status'] = 'FAIL_PROTECTED_INPUT_CHANGED'
        save(root/'summary.json', report)
        print(json.dumps({k:report[k] for k in ['status', 'checks', 'numerical'] if k in report}, indent=2), flush=True)
    return report['status'] != 'PASS'


if __name__ == '__main__':
    if len(sys.argv)>2 and sys.argv[1]=='--worker':
        mode = sys.argv[2]
        values = [Path(p) for p in sys.argv[3:7]] + sys.argv[7:]
        (multi_worker if mode=='multi' else reset_worker)(*values)
    else:
        sys.exit(main())
