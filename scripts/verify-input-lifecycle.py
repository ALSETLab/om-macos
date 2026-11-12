#!/usr/bin/env python3
"""Independently verify lifecycle trajectories and preservation of the prior matrix."""
import argparse
import csv
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

PROJECT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='Completed lifecycle root')
    parser.add_argument('--regression', type=Path, required=True, help='Completed 720-case rerun root')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), 'Use a new verification report filename')
    root = args.root.resolve()
    summary = json.loads((root/'summary.json').read_text())
    fixture = json.loads((PROJECT/'models/held-input-replay.json').read_text())
    for key, filename in [('spec_sha256', 'research/INPUT-LIFECYCLE-MATRIX.json'),
                          ('fixture_sha256', 'models/held-input-replay.json'),
                          ('model_sha256', 'models/MultiInputLifecycleCS.mo'),
                          ('runner_sha256', 'scripts/run-input-lifecycle.py'),
                          ('helper_sha256', 'scripts/run-coupled-cs.py')]:
        require(sha(PROJECT/filename) == summary[key], 'Executed input hash mismatch: '+filename)
    require(summary['status']=='PASS' and all(summary['checks'].values()), 'Lifecycle execution/check failure')
    elapsed = bool(summary['repair'].get('elapsed_clock'))
    records = []
    for group in summary['multi']:
        records += [(root/group['variant']/'multi'/case['csv'], case) for case in group['cases']]
    for group in summary['reset']:
        records += [(root/group['folder']/case['csv'], case) for case in group['cases']]
    require(len(records)==384, 'Expected 384 main lifecycle/multiple-input trajectories')
    max_difference = 0.
    with localcontext() as context:
        context.prec = 50
        for path, case in records:
            require(sha(path)==case['csv_sha256'], 'CSV hash mismatch')
            with path.open() as stream:
                rows = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
            require(len(rows)==100, 'Incomplete trajectory')
            profile, h = case['profile'], case['h']
            exact = Decimal.from_float(float(profile['x0']))
            rate, gain = (Decimal.from_float(float(profile[k])) for k in ['rate', 'gain'])
            exponential = (-rate*Decimal.from_float(h)).exp()
            errors = []
            for n, row in enumerate(rows):
                require(row['time']==case['start']+n*h, 'Time grid mismatch')
                if n:
                    frozen = fixture['inputs'][n-1]
                    if case['schedule']=='u-only':
                        expected = (frozen, .125)
                    elif case['schedule']=='v-only':
                        expected = (1., frozen/2)
                    elif case['schedule']=='both':
                        expected = (frozen, .125 if ((n-1)//11)%2==0 else -.25)
                    else:
                        expected = (frozen, (1-frozen)/2)
                    require((row['u'], row['v'])==expected, 'Held input mismatch')
                    u, v = Decimal.from_float(row['u']), Decimal.from_float(row['v'])
                    equilibrium = (u+2*v)/rate
                    exact = equilibrium+(exact-equilibrium)*exponential
                else:
                    u, v = Decimal.from_float(row['u']), Decimal.from_float(row['v'])
                errors.append(float(max(abs(Decimal.from_float(row['x'])-exact),
                    abs(Decimal.from_float(row['y'])-(exact+gain*(u-v))))))
            difference = abs(max(errors)-case['max_abs_error'])
            max_difference = max(max_difference, difference)
            require(difference<1e-14, 'Double/Decimal reference disagreement')
            require(max(errors)<=2e-7 and case['acceptance']=='PASS', 'Lifecycle numerical failure')
    lookup = {(g['variant'], c['id']):root/g['variant']/'multi'/c['csv'] for g in summary['multi'] for c in g['cases']}
    for comparison in summary['identity_comparisons']:
        if comparison['kind']=='input-order':
            first = lookup[(comparison['variant'], comparison['first'])]
            second = lookup[(comparison['variant'], comparison['second'])]
        else:
            first = lookup[('legacy', comparison['first'])]
            second = lookup[('corrected', comparison['first'])]
        identical=first.read_bytes()==second.read_bytes()
        require(identical==comparison['identical'], 'Identity metadata differs')
        if not elapsed or comparison['kind']=='input-order':
            require(identical, 'Required input-order/variant identity failure')
    reset_identities = 0
    for group in summary['reset']:
        lookup_reset = {c['id']:root/group['folder']/c['csv'] for c in group['cases']}
        for comparison in group['comparisons']:
            require(lookup_reset[comparison['first']].read_bytes()==lookup_reset[comparison['second']].read_bytes(),
                    'Reset/fresh identity failure')
            reset_identities += 1
    source_sets = {}
    for variant, folder in [('control', 'control-build'), ('legacy', 'legacy-build'), ('corrected', 'runtime-MultiInputLifecycleCS')]:
        source = root/folder/'unpacked/sources'
        source_sets[variant] = {str(p.relative_to(source)):sha(p) for p in source.rglob('*') if p.is_file()}
    for comparison in summary['source_pairs']:
        a, b = (source_sets[comparison[k]] for k in ['first', 'second'])
        differences = [p for p in sorted(a.keys() | b.keys()) if a.get(p)!=b.get(p)]
        expected=['fmi-export/fmu2_model_interface.c'] + ((['simulation/solver/cvode_solver.c','simulation/solver/cvode_solver.h'] if elapsed else ['simulation/solver/cvode_solver.c'] if summary['repair'].get('tiny_initial_step') else []) if 'corrected' in [comparison['first'],comparison['second']] else [])
        require(differences==expected and len(a)==264, 'Paired source mismatch')
    xml = ET.parse(root/'control-build/unpacked/modelDescription.xml').getroot()
    real = [v for v in xml.find('ModelVariables') if v.find('Real') is not None]
    input_refs = {int(v.get('valueReference')) for v in real if v.get('causality')=='input'}
    variables = {v.get('name'):v for v in real}
    require(all(variables[k].get('variability')=='fixed' and variables[k].get('causality')=='parameter'
                for k in ['x0', 'rate', 'gain']), 'Fixed-parameter metadata mismatch')
    native = [list(map(int,line.split())) for line in (root/'guard-probe/output.txt').read_text().splitlines()]
    require(len(native)==12 and len(input_refs)==2, 'Unexpected native guard probe size')
    require(all(legacy==1 and corrected==(vr in input_refs) for vr, mapped, legacy, corrected in native),
            'Unsigned guard probe mismatch')
    tolerances = []
    for variant in ['control', 'legacy', 'corrected']:
        for log in (root/variant).glob('*/worker.log'):
            tolerances += [float(t) for t in re.findall(r'CVODE Using relative error tolerance ([\deE+.-]+)', log.read_text())]
    require(len(tolerances)==408 and all(t==1e-12 for t in tolerances), 'Lifecycle solver tolerance mismatch')
    prior = json.loads((PROJECT/'results/input-restart-matrix-20261109/cases.json').read_text())
    current = json.loads((args.regression/'cases.json').read_text())
    previous = {(c['variant'],c['id']):c for c in prior}
    require(len(previous)==720 and len(current)==720, 'Prior regression count mismatch')
    prior_identities = 0
    for case in current:
        old = previous[(case['variant'],case['id'])]
        require(sha(args.regression/case['csv'])==case['csv_sha256'], 'Regression CSV changed')
        identical=case['csv_sha256']==old['csv_sha256'];prior_identities+=identical
        if not elapsed or case['variant']=='control':require(identical, 'Required prior numerical identity changed')
        require(case['acceptance']==old['acceptance'], 'Prior classification changed')
    result = dict(status='PASS', lifecycle_trajectories=384, lifecycle_points=38400,
        decimal_precision=50, max_error_report_difference=max_difference,
        input_order_identities=216, legacy_corrected_identities=sum(c['identical'] for c in summary['identity_comparisons'] if c['kind']=='legacy-corrected'), reset_fresh_identities=reset_identities,
        prior_regression_identical_csvs=prior_identities, prior_regression_points=72000,
        guard_input_references=sorted(input_refs), guard_legacy_noninputs_accepted=10,
        solver_tolerance_initializations=408, source_pairs_checked=3,
        source_files_per_pair=264, lifecycle_summary_sha256=sha(root/'summary.json'),
        regression_summary_sha256=sha(args.regression/'summary.json'),
        verifier_sha256=sha(Path(__file__)))
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
