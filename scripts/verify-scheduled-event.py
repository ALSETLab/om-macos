#!/usr/bin/env python3
"""Independently audit the bounded event findings, including incomplete trajectories."""
import argparse
import csv
from decimal import Decimal, localcontext, ROUND_CEILING
import hashlib
import itertools
import json
from pathlib import Path
import re
import zipfile

PROJECT=Path(__file__).resolve().parents[1]
NAME='ScheduledResetCS'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(value,message):
    if not value:
        raise ValueError(message)


def D(value):
    return Decimal.from_float(float(value))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matrix',type=Path,required=True)
    parser.add_argument('--trace',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    require(not args.output.exists(),'Fresh output required')
    root=args.matrix.resolve()
    summary=json.loads((root/'summary.json').read_text())
    spec=json.loads((PROJECT/'research/SCHEDULED-EVENT-MATRIX.json').read_text())
    result=dict(status='RUNNING',scope='Evidence verification; numerical suite retains its failures',cases=[],checks={},script_sha256=sha(Path(__file__)))
    try:
        for path,digest in summary['inputs'].items():
            require(sha(PROJECT/path)==digest,'Executed input changed: '+path)
        expected=set(itertools.product(spec['variants'],spec['steps'],spec['clocks'],spec['event_times'],spec['schedules']))
        actual=set()
        max_error=Decimal(0)
        max_rounding=0.
        max_gap=0.
        points=0
        observed_events=0
        for entry in summary['cases']:
            folder=root/entry['folder']
            case=json.loads((folder/'case.json').read_text())
            raw=json.loads((folder/'result.json').read_text())
            require(all(entry[k]==v for k,v in raw.items()),'Summary differs from worker')
            key=(case['variant'],case['step'],case['clock'],case['event_time'],case['schedule'])
            if not entry['repeat']:
                require(key not in actual,'Duplicate main case')
                actual.add(key)
            path=folder/'trajectory.csv'
            rows=list(csv.DictReader(path.open()))
            require(len(rows)==len(entry['observations']),'Partial report/CSV mismatch')
            h,event=case['step'],case['event_time']
            k=int((Decimal(str(event))/Decimal(str(h))).to_integral_value(rounding=ROUND_CEILING))
            switch={'constant':None,'last-before':k-1,'first-at-or-after':k,'next-boundary':k+1}[case['schedule']]
            with localcontext() as ctx:
                ctx.prec=50
                x=Decimal('.5'); count=0; stamp=Decimal(-1); snap=Decimal(0)
                clock=0.; previous=0.; case_max=Decimal(0); fired=None
                for index,row in enumerate(rows):
                    n=int(row['n'])
                    require(n==index-1,'Nonconsecutive rows')
                    if n==-1:
                        point=end=0.; u=spec['initial_input']
                    else:
                        clock+=h
                        point=n*h if case['clock']=='indexed' else clock-h
                        end=point+h
                        max_gap=max(max_gap,abs(point-previous))
                        previous=end
                        u=spec['initial_input'] if switch is None or n<switch else spec['changed_input']
                    require(float(row['point'])==point and float(row['end'])==end and float(row['u'])==u,'Wrong clock or input schedule')
                    start_time,end_time=D(point),D(end)
                    if n>=0:
                        if not count and D(event)<=end_time:
                            count=1; stamp=max(D(event),start_time); snap=D(u)
                            x=Decimal('-.75'); start_time=stamp
                            fired=dict(n=n,point=point,end=end,stamp=float(stamp),held_input=u)
                        equilibrium=D(u)/2
                        x=equilibrium+(x-equilibrium)*(-2*(end_time-start_time)).exp()
                    y=x+D(u)/4
                    error=max(abs(D(row['x'])-x),abs(D(row['y'])-y))
                    require(error<=D(spec['acceptance_max_abs']),'An observed point exceeds the frozen numerical bound')
                    require(int(row['event_count'])==count and abs(D(row['event_stamp'])-stamp)<=D(spec['event_stamp_max_abs']) and D(row['event_input'])==snap,'Observed event ordering mismatch')
                    o=entry['observations'][index]
                    require(o['event_pass'] and o['expected_count']==count and o['expected_input']==float(snap) and o['expected_stamp']==float(stamp),'Runner event reference mismatch')
                    max_rounding=max(max_rounding,abs(float(error)-o['max_abs_error']))
                    case_max=max(case_max,error)
                max_error=max(max_error,case_max)
            points+=len(rows)
            observed_events+=fired is not None
            complete=len(rows)==round(spec['stop']/h)+1
            if complete:
                require(entry['status']=='PASS' and entry['worker_exit']==0 and sha(path)==entry['csv_sha256'],'Complete case mismatch')
                failure=None
            else:
                log=(folder/'worker.log').read_text()
                require(entry['status']=='FAIL' and entry['worker_exit']==1 and 'fmi2DoStep failed with status 4 (fatal)' in log,'Partial case lacks fatal-call evidence')
                failure=dict(next_step=len(rows)-1,exception=entry['exception'])
            result['cases'].append(dict(folder=entry['folder'],repeat=entry['repeat'],variant=case['variant'],complete=complete,observed_points=len(rows),
                observed_max_abs=str(case_max),event=fired,failure=failure,csv_sha256=sha(path)))
        require(actual==expected,'Main matrix incomplete')
        require(len(result['cases'])==spec['expected']['main_cases']+spec['expected']['repeat_cases'],'Wrong case count')
        repeats=[]
        for entry in summary['cases']:
            if entry['repeat']:
                first=root/entry['folder'].removesuffix('-repeat')/'trajectory.csv'
                second=root/entry['folder']/'trajectory.csv'
                require(first.read_bytes()==second.read_bytes(),'Repeat differs, including partial CSV')
                repeats.append(dict(folder=entry['folder'],complete=entry['status']=='PASS',identical=True))
        require(len(repeats)==16,'Wrong repeat count')
        result['repeat_comparisons']=repeats
        result['observations']=dict(points=points,planned_points=spec['expected']['total_points'],missing_after_fatal=spec['expected']['total_points']-points,
            trajectories_with_observed_event=observed_events,max_abs_error=str(max_error),max_double_reference_difference=max_rounding,max_adjacent_call_gap=max_gap)
        require(max_rounding<2e-15 and max_gap<1e-14,'Unexpected reference rounding or clock gap')
        # Recompute source hashes and bind both platform names to the same native binary.
        sources={}
        original=root/'export'/(NAME+'.fmu')
        with zipfile.ZipFile(original) as archive:
            original_sources={n.removeprefix('sources/'):hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist() if n.startswith('sources/') and not n.endswith('/')}
        for variant,tree in [('control',root/'control-build/unpacked/sources'),('corrected',root/('runtime-'+NAME)/'unpacked/sources')]:
            sources[variant]={str(p.relative_to(tree)):sha(p) for p in tree.rglob('*') if p.is_file()}
            require(sources[variant]==summary['source_pair']['hashes'][variant],'Source receipt mismatch')
            with zipfile.ZipFile(root/variant/(NAME+'_ARM64.fmu')) as archive:
                for name,digest in sources[variant].items():
                    require(hashlib.sha256(archive.read('sources/'+name)).hexdigest()==digest,'FMU/source mismatch')
                a=archive.read('binaries/darwin64/'+NAME+'.dylib')
                b=archive.read('binaries/aarch64-darwin/'+NAME+'.dylib')
                require(a==b,'Platform alias differs')
            require(sha(Path(summary['fmus'][variant]['destination']))==summary['fmus'][variant]['destination_sha256'],'FMU hash mismatch')
        require(original_sources==sources['control'],'Control differs from original export sources')
        changed=[p for p in sources['control'] if sources['control'][p]!=sources['corrected'][p]]
        require(changed==['fmi-export/fmu2_model_interface.c'],'Unexpected source change')
        source=root/'control-build/unpacked/sources'
        events=(source/(NAME+'_05evt.c')).read_text()
        generated=(source/(NAME+'.c')).read_text()
        require('samplesInfo[i].start =' in events and 'eventTime PARAM' in events and 'samplesInfo[i].interval = 10.0' in events,'Sample scheduling missing')
        require('reinit($outputAlias_x,  -0.75)' in generated and 'eventStamp = time' in generated and 'eventInput = u' in generated,'Event equations missing')
        result['source_pair']=dict(files=len(sources['control']),changed=changed,original_matches_control=True,generated_event_code_checked=True)
        for command in summary['commands']:
            require(sha(root/command['log'])==command['log_sha256'],'Command log hash mismatch')
        require(len(summary['commands'])==85,'Missing build or worker command')
        result['command_counts']=dict(total=85,zero_exit=sum(c['exit']==0 for c in summary['commands']),nonzero_exit=sum(c['exit']!=0 for c in summary['commands']))
        # Trace must add only two observational statements to the exact baseline solver file.
        trace=json.loads((args.trace/'summary.json').read_text())
        trace_cases=[]
        for variant in spec['variants']:
            tree=args.trace/variant/'unpacked/sources'
            for name,digest in sources[variant].items():
                candidate=tree/name
                if name=='simulation/solver/cvode_solver.c':
                    clean=''.join(line for line in candidate.read_text().splitlines(True) if 'fprintf(stderr, "EVENT_CVODE' not in line)
                    require(hashlib.sha256(clean.encode()).hexdigest()==digest,'Trace contains a functional solver change')
                    require(candidate.read_text().count('fprintf(stderr, "EVENT_CVODE')==2,'Missing trace markers')
                else:
                    require(sha(candidate)==digest,'Trace changed another source')
            ready=Path(trace['builds'][variant]['alias']['destination'])
            require(sha(ready)==trace['builds'][variant]['alias']['destination_sha256'],'Trace FMU hash mismatch')
            with zipfile.ZipFile(ready) as archive:
                for p in tree.rglob('*'):
                    if p.is_file():
                        require(archive.read('sources/'+str(p.relative_to(tree)))==p.read_bytes(),'Trace archive source mismatch')
                require(archive.read('binaries/darwin64/'+NAME+'.dylib')==archive.read('binaries/aarch64-darwin/'+NAME+'.dylib'),'Trace alias differs')
        for c in trace['cases']:
            folder=args.trace/c['variant']/c['name']
            require((folder/'trajectory.csv').read_bytes()==(root/c['variant']/c['name']/'trajectory.csv').read_bytes(),'Observational trace changed trajectory')
            log=(folder/'worker.log').read_text()
            before=re.findall(r'EVENT_CVODE before current=(\S+) target=(\S+) restart=(\d+) initialized=(\d+)',log)
            after=re.findall(r'EVENT_CVODE after flag=(-?\d+) returned=(\S+) target=(\S+)',log)
            require(len(before)==len(after)==len(c['records']),'Trace count mismatch')
            for a,b,record in zip(before,after,c['records']):
                require(record==dict(start=float(a[0]),target=float(a[1]),restart=int(a[2]),initialized=int(a[3]),flag=int(b[0]),returned=float(b[1]),duration=float(a[1])-float(a[0])),'Trace parsing mismatch')
            failures=[r for r in c['records'] if r['flag']<0]
            require(all(r['flag']==-27 and r['restart']==1 and 0<r['duration']<4.440892098500626e-16 for r in failures),'Unexpected failure mechanism')
            trace_cases.append(dict(variant=c['variant'],case=c['name'],exit=c['exit'],csv_identical=True,failures=failures))
        require(len(trace_cases)==4 and sum(bool(c['failures']) for c in trace_cases)==3,'Missing diagnostic contrast')
        for command in trace['commands']:
            require(sha(args.trace/command['log'])==command['log_sha256'],'Trace command log mismatch')
        result['traces']=trace_cases
        require(summary['protected_before']==summary['protected_after']==trace['protected_before']==trace['protected_after'],'Protected installation changed')
        require(all(sha(Path(p))==digest for p,digest in summary['protected_before'].items()),'Protected file now changed')
        result.update(status='VERIFIED_FINDINGS',matrix_status=summary['status'],protected_files_unchanged=len(summary['protected_before']),
            completed=sum(c['complete'] for c in result['cases']),fatal=sum(not c['complete'] for c in result['cases']),
            checks=dict(input_binding=True,matrix_grid=True,all_available_observations_within_bound=True,partial_failures_retained=True,
                repeat_full_and_partial_identity=True,source_and_archive_binding=True,observational_trace_only=True,protected_hashes=True))
    except Exception as error:
        result.update(status='FAIL',exception=repr(error))
        raise
    finally:
        args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['cases','repeat_comparisons','traces']},indent=2))


if __name__=='__main__':
    main()
