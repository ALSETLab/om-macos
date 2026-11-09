#!/usr/bin/env python3
"""Diagnose the fixed StageB held-input replay; never modify an installed runtime."""
import argparse
import csv
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import runpy
import subprocess
import sys
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
FIXTURE = PROJECT/'models/held-input-replay.json'
FIELDS = ['phase', 'returned_time', 'target', 'internal_time', 'last_step', 'next_step',
          'steps', 'rhs_evaluations', 'error_test_failures', 'last_order', 'next_order',
          'state', 'event_restart', 'flag', 'estimated_local_error', 'error_weight']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2)+'\n')


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Unexpected runtime source layout: '+old[:70])
    return text.replace(old, new, 1)


def instrument(source, variant, boundary, h):
    start = source.index('int cvode_solver_fmi_step(')
    head, body = source[:start], source[start:]
    body = replace_once(body, '  N_VSetArrayPointer(states, cvodeData->y);',
        '  held_trace(cvodeData, solverInfo, tNext, states[0], "before", 0);\n  N_VSetArrayPointer(states, cvodeData->y);')
    body = replace_once(body, '  /* Error handling */',
        '  held_trace(cvodeData, solverInfo, tNext, states[0], "after", flag);\n  /* Error handling */')
    if variant == 'internal':
        call = '''  flag = CVode(cvodeData->cvode_mem,
               tNext,
               cvodeData->y,
               &(solverInfo->currentTime),
               CV_NORMAL);'''
        replacement = f'''  if (tNext > {boundary-h/5:.17g}) {{
    do {{
      flag = CVode(cvodeData->cvode_mem, tNext, cvodeData->y,
                   &(solverInfo->currentTime), CV_ONE_STEP);
      held_trace(cvodeData, solverInfo, tNext, states[0], "internal", flag);
    }} while (flag >= 0 && solverInfo->currentTime < tNext);
  }} else {{
{call}
  }}'''
        body = replace_once(body, call, replacement)
    if variant == 'restart-last':
        body = replace_once(body, 'solverInfo->didEventStep || !cvodeData->isInitialized',
            f'solverInfo->didEventStep || !cvodeData->isInitialized || (solverInfo->currentTime > {boundary-h/5:.17g} && solverInfo->currentTime < {boundary+h/5:.17g})')
    return head+(PROJECT/'research/cvode-held-input-trace.c.inc').read_text()+'\n'+body


def trace_rows(path):
    rows = []
    for line in path.read_text().splitlines():
        if not line.startswith('HELD_TRACE,'):
            continue
        items = line.split(',')[1:]
        if len(items) != len(FIELDS):
            raise ValueError('Incomplete diagnostic row')
        rows.append({k: v if k == 'phase' else float(v) for k, v in zip(FIELDS, items)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--source-fmu', type=Path, required=True)
    parser.add_argument('--install', type=Path, required=True)
    args = parser.parse_args()
    root, source, prefix = args.root.resolve(), args.source_fmu.resolve(), args.install.resolve()
    if source.stem != 'StageB':
        parser.error('Use the unmodified StageB.fmu from the coupled export recipe')
    root.mkdir(parents=True, exist_ok=False)
    fixture = json.loads(FIXTURE.read_text())
    h, count = fixture['step'], len(fixture['inputs'])
    boundary = (count-1)*h
    replay = runpy.run_path(str(PROJECT/'scripts/run-held-input-replay.py'))
    prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
    report = dict(status='RUNNING', fixture_sha256=sha(FIXTURE), source_fmu_sha256=sha(source),
                  python=platform.python_version(), architecture=platform.machine(),
                  boundary=boundary, cases=[], commands=[], builds=[])
    protected = [source, prefix/'bin/omc']
    app = prefix.parents[2]
    for relative in ['Contents/MacOS/OMEdit.bin', 'Contents/PlugIns/platforms/libqcocoa.dylib']:
        candidate = app/relative
        if candidate.is_file():
            protected.append(candidate)
    report['protected_before'] = {str(p): sha(p) for p in protected}
    env = os.environ.copy()
    env['PATH'] = str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin'
    env['PYTHONDONTWRITEBYTECODE'] = '1'

    def execute(argv, cwd, log):
        command = list(map(str, argv))
        print(str(log.relative_to(root)), flush=True)
        with log.open('w') as f:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=180)
        report['commands'].append(dict(argv=command, cwd=str(cwd), log=str(log), exit=result.returncode))
        save(root/'summary.json', report)
        if result.returncode:
            raise RuntimeError('Command failed: '+str(log))

    try:
        baselines = {}
        for variant in ['baseline', 'boundary', 'internal', 'restart-last']:
            folder = root/variant
            folder.mkdir()
            fmu = folder/'StageB_ARM64.fmu'
            if variant == 'baseline':
                prepare(source, fmu)
            else:
                unpacked = folder/'unpacked'
                unpacked.mkdir()
                with zipfile.ZipFile(source) as z:
                    z.extractall(unpacked)
                runtime = unpacked/'sources/simulation/solver/cvode_solver.c'
                before = runtime.read_text()
                after = instrument(before, variant, boundary, h)
                runtime.write_text(after)
                patch = folder/'diagnostic.patch'
                patch.write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                    fromfile='a/simulation/solver/cvode_solver.c', tofile='b/simulation/solver/cvode_solver.c')))
                cmake = prefix/'bin/cmake'
                execute([cmake, '-S', unpacked/'sources', '-B', folder/'build', '-G', 'Ninja',
                    '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DCMAKE_C_COMPILER=/usr/bin/clang',
                    '-DCMAKE_OSX_ARCHITECTURES=arm64', '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'], folder, folder/'configure.log')
                execute([cmake, '--build', folder/'build', '--parallel', '4', '--target', 'create_fmu'], folder, folder/'build.log')
                metadata = prepare(folder/'StageB.fmu', fmu)
                metadata.update(variant=variant, original_runtime_sha256=hashlib.sha256(before.encode()).hexdigest(),
                    instrumented_runtime_sha256=sha(runtime), patch_sha256=sha(patch))
                report['builds'].append(metadata)
            for clock in ['indexed', 'accumulated']:
                output, log = folder/(clock+'.csv'), folder/(clock+'.log')
                execute([sys.executable, PROJECT/'scripts/run-held-input-replay.py', '--worker', fmu, FIXTURE, output, clock], folder, log)
                result, grid = replay['assess'](output, fixture)
                case = dict(variant=variant, clock=clock, **result)
                report['cases'].append(case)
                if variant == 'baseline':
                    baselines[clock] = (output, grid)
                    if result['acceptance'] != ('FAIL' if clock == 'indexed' else 'PASS'):
                        raise ValueError('Baseline no longer reproduces the recorded clock behavior')
                    continue
                rows = trace_rows(log)
                with (folder/(clock+'-trace.csv')).open('w', newline='') as f:
                    writer = csv.DictWriter(f, FIELDS, lineterminator='\n')
                    writer.writeheader()
                    writer.writerows(rows)
                starts = [r for r in rows if r['phase']=='before']
                ends = [r for r in rows if r['phase']=='after']
                if len(starts) != count or len(ends) != count:
                    raise ValueError('Expected one integration call per communication interval')
                case['communication_intervals'] = len(starts)
                if variant in ['boundary', 'internal']:
                    case['baseline_csv_byte_identical'] = output.read_bytes()==baselines[clock][0].read_bytes()
                    if not case['baseline_csv_byte_identical']:
                        raise ValueError('Instrumentation changed numerical results')
                if variant == 'internal':
                    first = next(r for r in rows if r['phase']=='internal' and r['target'] > boundary+h/2)
                    entry = starts[-1]
                    dt = first['returned_time']-entry['returned_time']
                    local_exact = math.exp(-2*dt)*entry['state']+(1-math.exp(-2*dt))*fixture['inputs'][-1]/2
                    case['first_accepted_step'] = dict(first, exact_from_boundary=local_exact,
                        actual_local_error=first['state']-local_exact,
                        weighted_estimate=abs(first['estimated_local_error']*first['error_weight']),
                        preceding_error_test_failures=first['error_test_failures']-entry['error_test_failures'])
                if variant == 'restart-last':
                    case['earlier_grid_bit_identical'] = all(grid[n]==baselines[clock][1][n] for n in range(count))
                    exact = fixture['initial_state']
                    for u in fixture['inputs']:
                        exact=math.exp(-2*h)*exact+(1-math.exp(-2*h))*u/2
                    case['final_abs_error'] = abs(grid[count]-exact)
                    if not case['earlier_grid_bit_identical'] or result['acceptance'] != 'PASS':
                        raise ValueError('Single-boundary intervention did not isolate the failure')
        report['status'] = 'PASS'
        report['meaning'] = 'Diagnostic controls preserve the failing baseline; a final-boundary-only restart removes its threshold failure.'
    except Exception as e:
        report.update(status='FAIL', error=str(e))
        raise
    finally:
        report['protected_unchanged'] = all(sha(Path(p))==v for p,v in report['protected_before'].items())
        if not report['protected_unchanged']:
            report.update(status='FAIL', error='Protected input/app files changed')
        save(root/'summary.json', report)
    if report['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
