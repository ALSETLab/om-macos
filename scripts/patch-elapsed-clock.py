#!/usr/bin/env python3
"""Opt-in per-instance FMI clock translation; no change to installed runtimes."""
import difflib,hashlib
from pathlib import Path

def apply(sources):
    sources=Path(sources);c=sources/'simulation/solver/cvode_solver.c';h=c.with_suffix('.h')
    before_c=c.read_text();before_h=h.read_text()
    if 'fmiTimeOrigin' in before_c+before_h or 'tinyInitialStep' in before_c:
        raise ValueError('Expected unmodified solver clock without tiny-hint policy')
    code=before_c
    def replace(old,new):
        nonlocal code
        if code.count(old)!=1:raise ValueError('Unexpected source layout: '+old[:80])
        code=code.replace(old,new)
    replace('  data = cvodeData->simData->data;\n  threadData = cvodeData->simData->threadData;\n', '''  data = cvodeData->simData->data;
  threadData = cvodeData->simData->threadData;
#ifdef OMC_FMI_RUNTIME
  /* Keep generated equations and context timestamps in physical model time. */
  time += cvodeData->fmiTimeOrigin;
#endif
''')
    replace('  infoStreamPrint(OMC_LOG_SOLVER_V, 1, "### eval rootsFunctionCVODE ###");', '''#ifdef OMC_FMI_RUNTIME
  time += cvodeData->fmiTimeOrigin;
#endif
  infoStreamPrint(OMC_LOG_SOLVER_V, 1, "### eval rootsFunctionCVODE ###");''')
    replace('  cvodeData->isInitialized = FALSE;', '''  cvodeData->isInitialized = FALSE;
#ifdef OMC_FMI_RUNTIME
  cvodeData->fmiTimeOrigin = data->simulationInfo->startTime;
#endif''')
    replace('                   data->simulationInfo->startTime,', '''#ifdef OMC_FMI_RUNTIME
                   0.0,
#else
                   data->simulationInfo->startTime,
#endif''')
    replace('  flag = CVodeReInit(cvodeData->cvode_mem,\n                     solverInfo->currentTime,', '''#ifdef OMC_FMI_RUNTIME
  /* Rebase only where the existing policy already invalidates history. */
  cvodeData->fmiTimeOrigin = solverInfo->currentTime;
#endif
  flag = CVodeReInit(cvodeData->cvode_mem,
#ifdef OMC_FMI_RUNTIME
                     0.0,
#else
                     solverInfo->currentTime,
#endif''')
    start=code.index('int cvode_solver_fmi_step(');end=code.index('\n#endif /* OMC_FMI_RUNTIME */',start);block=code[start:end]
    block=block.replace('  int retVal = 0;','  int retVal = 0;\n  realtype localTarget, localReturned;')
    block=block.replace('  flag = CVodeSetStopTime(cvodeData->cvode_mem, tNext);','''  localTarget = tNext - cvodeData->fmiTimeOrigin;
  localReturned = solverInfo->currentTime - cvodeData->fmiTimeOrigin;
  flag = CVodeSetStopTime(cvodeData->cvode_mem, localTarget);''')
    block=block.replace('               tNext,','               localTarget,').replace('               &(solverInfo->currentTime),','               &localReturned,')
    block=block.replace('  /* Error handling */','''  solverInfo->currentTime = cvodeData->fmiTimeOrigin + localReturned;
  FILTERED_LOG(comp, fmi2OK, LOG_ALL, "EPOCH_STEP origin=%.17g target=%.17g returned=%.17g physical=%.17g", cvodeData->fmiTimeOrigin, localTarget, localReturned, solverInfo->currentTime)
  /* Error handling */''')
    code=code[:start]+block+code[end:]
    needle='  CVODE_USERDATA *simData;'
    if before_h.count(needle)!=1:raise ValueError('Unexpected CVODE structure')
    header=before_h.replace(needle,needle+'''
#ifdef OMC_FMI_RUNTIME
  double fmiTimeOrigin;       /* Per-instance physical epoch, reset with history. */
#endif''')
    metadata=dict(policy='fmi-restart-elapsed-clock-v1',files=[])
    patches=[]
    for p,old,new in [(c,before_c,code),(h,before_h,header)]:
        p.write_text(new);name=str(p.relative_to(sources))
        metadata['files'].append(dict(path=name,before_sha256=hashlib.sha256(old.encode()).hexdigest(),after_sha256=hashlib.sha256(new.encode()).hexdigest()))
        patches.append(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+name,tofile='b/'+name)))
    metadata['patch_text']=''.join(patches)
    return metadata
