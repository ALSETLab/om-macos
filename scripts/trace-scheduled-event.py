#!/usr/bin/env python3
"""Observe CVODE substep boundaries on four existing scheduled-event cases."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
NAME = 'ScheduledResetCS'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matrix',type=Path,required=True)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--install',type=Path,required=True)
    args=parser.parse_args()
    root,matrix,prefix=args.root.resolve(),args.matrix.resolve(),args.install.resolve()
    if root.exists() or root.is_relative_to(PROJECT) or 'Dropbox' in root.parts:
        raise ValueError('Fresh external unsynchronized directory required')
    root.mkdir(parents=True)
    report=dict(status='RUNNING',commands=[],builds={},cases=[],script_sha256=sha(Path(__file__)))
    original_summary=json.loads((matrix/'summary.json').read_text())
    protected={p:sha(Path(p)) for p in original_summary['protected_before']}
    report['protected_before']=protected
    env=dict(os.environ,PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',
             DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',PYTHONDONTWRITEBYTECODE='1')
    def save():
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    def execute(argv,cwd,log,tolerate=False):
        with log.open('w') as stream:
            r=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
        report['commands'].append(dict(argv=list(map(str,argv)),log=str(log.relative_to(root)),exit=r.returncode,log_sha256=sha(log)))
        save()
        if r.returncode and not tolerate:
            raise RuntimeError('Command failed: '+str(log))
        return r.returncode
    try:
        runner=PROJECT/'scripts/run-scheduled-event.py'
        before=runner.read_text()
        after=before.replace('slave.instantiate()','slave.instantiate(loggingOn=True)').replace(
            'slave.doStep(currentCommunicationPoint=point, communicationStepSize=h)',
            "print(f'HOST_STEP n={n} point={point!r} h={h!r} end={end!r} u={u!r}', flush=True)\n                slave.doStep(currentCommunicationPoint=point, communicationStepSize=h)")
        (root/'logging-worker.py').write_text(after)
        (root/'logging-only.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/run-scheduled-event.py',tofile='b/logging-worker.py')))
        prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        for variant in ['control','corrected']:
            folder=root/variant
            unpacked=folder/'unpacked'
            unpacked.mkdir(parents=True)
            original=Path(original_summary['fmus'][variant]['source'])
            with zipfile.ZipFile(original) as archive:
                archive.extractall(unpacked)
            source=unpacked/'sources/simulation/solver/cvode_solver.c'
            before=source.read_text()
            start=before.index('int cvode_solver_fmi_step(ModelInstance *comp, double tNext, double* states)')
            end=before.index('\n#endif /* OMC_FMI_RUNTIME */',start)
            block=before[start:end]
            block=block.replace('  N_VSetArrayPointer(states, cvodeData->y);',
                '  fprintf(stderr, "EVENT_CVODE before current=%.17g target=%.17g restart=%d initialized=%d\\n", solverInfo->currentTime, tNext, solverInfo->didEventStep, cvodeData->isInitialized);\n  N_VSetArrayPointer(states, cvodeData->y);')
            block=block.replace('  /* Error handling */',
                '  fprintf(stderr, "EVENT_CVODE after flag=%d returned=%.17g target=%.17g\\n", flag, solverInfo->currentTime, tNext);\n  /* Error handling */')
            after=before[:start]+block+before[end:]
            if after.count('EVENT_CVODE')!=2 or before==after:
                raise ValueError('Unexpected trace layout')
            source.write_text(after)
            patch=folder/'observational.patch'
            patch.write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/cvode_solver.c',tofile='b/cvode_solver.c')))
            cmake=prefix/'bin/cmake'
            execute([cmake,'-S',unpacked/'sources','-B',folder/'build','-G','Ninja','-DCMAKE_POLICY_VERSION_MINIMUM=3.5',
                '-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],folder,folder/'configure.log')
            execute([cmake,'--build',folder/'build','--parallel','4','--target','create_fmu'],folder,folder/'build.log')
            ready=folder/(NAME+'_traced.fmu')
            alias=prepare(folder/(NAME+'.fmu'),ready)
            report['builds'][variant]=dict(original_sha256=sha(original),trace_source_before=hashlib.sha256(before.encode()).hexdigest(),trace_source_after=sha(source),patch_sha256=sha(patch),alias=alias)
            for name in ['h0.05-accumulated-e1.0-constant','h0.1-accumulated-e1.0-first-at-or-after']:
                out=folder/name
                out.mkdir()
                argv=[sys.executable,root/'logging-worker.py','--worker',ready,PROJECT/'research/SCHEDULED-EVENT-MATRIX.json',matrix/variant/name/'case.json',out]
                code=execute(argv,out,out/'worker.log',True)
                log=(out/'worker.log').read_text()
                records=[]
                current=None
                for line in log.splitlines():
                    m=re.search(r'EVENT_CVODE before current=(\S+) target=(\S+) restart=(\d+) initialized=(\d+)',line)
                    if m:
                        current=dict(start=float(m[1]),target=float(m[2]),restart=int(m[3]),initialized=int(m[4]))
                    m=re.search(r'EVENT_CVODE after flag=(-?\d+) returned=(\S+) target=(\S+)',line)
                    if m:
                        if current is None:
                            raise ValueError('Missing trace start')
                        records.append(dict(**current,flag=int(m[1]),returned=float(m[2]),duration=current['target']-current['start']))
                        current=None
                report['cases'].append(dict(variant=variant,name=name,exit=code,records=records,
                    csv_identical=(out/'trajectory.csv').read_bytes()==(matrix/variant/name/'trajectory.csv').read_bytes()))
                save()
        report['status']='OBSERVATIONS_COMPLETE' if all(c['csv_identical'] for c in report['cases']) else 'FAIL'
    except Exception as error:
        report.update(status='FAIL',exception=repr(error))
        raise
    finally:
        report['protected_after']={p:sha(Path(p)) for p in protected}
        report['protected_unchanged']=protected==report['protected_after']
        if not report['protected_unchanged']:
            report['status']='FAIL'
        save()
    print(json.dumps(dict(status=report['status'],cases=[dict(variant=c['variant'],name=c['name'],exit=c['exit'],identical=c['csv_identical'],failures=[r for r in c['records'] if r['flag']<0]) for c in report['cases']]),indent=2))


if __name__=='__main__':
    main()
