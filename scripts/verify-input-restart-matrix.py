#!/usr/bin/env python3
"""Independently check the saved bounded matrix using 50-digit scalar solutions."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import re

PROJECT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.output.exists():
        parser.error('Use a new verification output filename')
    cases = json.loads((root/'cases.json').read_text())
    summary = json.loads((root/'summary.json').read_text())
    spec_path = PROJECT/'research/INPUT-RESTART-MATRIX.json'
    spec = json.loads(spec_path.read_text())
    fixture_path = PROJECT/'models/held-input-replay.json'
    fixture = json.loads(fixture_path.read_text())
    require(sha(spec_path) == summary['spec_sha256'], 'Specification hash mismatch')
    require(sha(fixture_path) == summary['fixture_sha256'], 'Fixture hash mismatch')
    worst_difference = 0.
    passed = Counter()
    with localcontext() as context:
        context.prec = 50
        for case in cases:
            path = root/case['csv']
            require(sha(path) == case['csv_sha256'], 'CSV hash mismatch: '+case['id'])
            with path.open() as stream:
                rows = [{k:float(v) for k, v in r.items()} for r in csv.DictReader(stream)]
            require(len(rows) == 100 and all(math.isfinite(v) for row in rows for v in row.values()),
                    'Incomplete/nonfinite trajectory: '+case['id'])
            config = spec['families'][case['family']]
            rate = Decimal(config['rate'])
            gain = Decimal.from_float(float(config['direct_gain']))
            exact = Decimal.from_float(float(case['initial_state']))
            h = case['h']
            exponential = (-rate*Decimal.from_float(h)).exp()
            schedule = case['schedule']
            if schedule.startswith('replay'):
                expected_inputs = fixture['inputs']
            elif schedule == 'steps':
                expected_inputs = [1.]*33 + [-.5]*33 + [.75]*33
            else:
                expected_inputs = [.75]*99
            initial_input = config['default_input'] if case['phase'] == 'first-step' else expected_inputs[0]
            require(rows[0]['u'] == initial_input and rows[0]['time'] == 0, 'Initial input/grid mismatch')
            errors = []
            for n, row in enumerate(rows):
                if n:
                    require(row['time'] == n*h and row['u'] == expected_inputs[n-1], 'Input/grid mismatch')
                    u = Decimal.from_float(row['u'])
                    # Independent 50-digit evolution in equilibrium form.
                    exact = u/rate + (exact-u/rate)*exponential
                state = Decimal.from_float(row[config['state_variable']])
                error = abs(state-exact)
                if 'y' in row:
                    error = max(error, abs(Decimal.from_float(row['y']) -
                                           (exact+gain*Decimal.from_float(row['u']))))
                errors.append(float(error))
            difference = abs(max(errors)-case['max_abs_error'])
            worst_difference = max(worst_difference, difference)
            require(difference < 1e-14, 'Reported error disagrees with high-precision reference')
            acceptance = 'PASS' if max(errors) <= spec['acceptance_max_abs'] else 'FAIL'
            require(case['acceptance'] == acceptance, 'Numerical classification mismatch')
            expected_count = 0 if case['phase'] == 'first-step' else 1
            expected_count += (1 if schedule == 'constant-once' else
                               198 if schedule in ['replay-duplicate', 'restore-constant'] else 99)
            require(case['setter_calls'] == expected_count, 'Setter count mismatch')
            passed[(case['variant'], acceptance)] += 1
    lookup = {c['variant']+'/'+c['id']:c for c in cases}
    require(len(cases) == 720 and len(lookup) == 720, 'Case count/uniqueness mismatch')
    require(len(summary['identity_comparisons']) == 324, 'Identity comparison count mismatch')
    for pair in summary['identity_comparisons']:
        first, second = (root/lookup[pair[key]]['csv'] for key in ['first', 'second'])
        require(first.read_bytes() == second.read_bytes(), 'Trajectory identity mismatch')
    require(len(summary['builds']) == 4 and all(
        c['source_files_compared'] == 264 and c['changed_sources'] == ['fmi-export/fmu2_model_interface.c'] + (['simulation/solver/cvode_solver.c','simulation/solver/cvode_solver.h'] if c.get('elapsed_clock') else ['simulation/solver/cvode_solver.c'] if c.get('tiny_initial_step') else [])
        for c in summary['builds']), 'Paired-source metadata mismatch')
    require(len(summary['commands']) == 28 and all(c['exit'] == 0 for c in summary['commands']),
            'Command count/status mismatch')
    require(len(summary['groups']) == 8 and sum(g['cases'] for g in summary['groups']) == 720,
            'Worker group count mismatch')
    tolerance_instances = 0
    for group in summary['groups']:
        logfile = root/f"{group['family']}-t{group['tolerance']:g}"/group['variant']/'worker.log'
        tolerances = [float(t) for t in re.findall(
            r'CVODE Using relative error tolerance ([\deE+.-]+)', logfile.read_text())]
        require(len(tolerances) == group['cases'] and all(t == group['tolerance'] for t in tolerances),
                'Effective solver tolerance mismatch')
        tolerance_instances += len(tolerances)
    require(summary['protected_unchanged'] and summary['spec_unchanged'] and summary['fixture_unchanged'],
            'Protected input changed')
    result = dict(status='PASS',
        method='Independent 50-digit Decimal exact solution, original input schedule, grid, setter counts, CSV byte/hash checks and actual solver tolerance logs.',
        cases=720, identity_comparisons=324, csv_points=72000,
        max_difference_from_float_report=worst_difference,
        classifications={variant+'_'+status:count for (variant, status), count in passed.items()},
        source_pairs=4, source_files_per_pair=264, commands=28,
        effective_tolerance_instances=tolerance_instances, spec_sha256=summary['spec_sha256'],
        cases_json_sha256=sha(root/'cases.json'), summary_json_sha256=sha(root/'summary.json'),
        verification_script_sha256=sha(Path(__file__)))
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
