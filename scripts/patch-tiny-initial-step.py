#!/usr/bin/env python3
"""Opt-in FMU-local candidate; leave accepted runtime installations untouched."""
import difflib
import hashlib
from pathlib import Path


def apply(source):
    source=Path(source)
    before=source.read_text()
    start=before.index('int cvode_solver_fmi_step(ModelInstance *comp, double tNext, double* states)')
    end=before.index('\n#endif /* OMC_FMI_RUNTIME */',start)
    block=before[start:end]
    if 'tinyInitialStep' in block:
        raise ValueError('Candidate already applied')
    block=block.replace('  int retVal = 0;', '  int retVal = 0;\n  int restarted, tinyInitialStep = 0;\n  realtype startupSpan;')
    needle='  if (solverInfo->didEventStep || !cvodeData->isInitialized)    // TODO Save if we have had an event'
    if block.count(needle)!=1:
        raise ValueError('Unexpected restart layout')
    block=block.replace(needle,'  restarted = solverInfo->didEventStep || !cvodeData->isInitialized;\n  if (restarted)')
    insertion='''  /* Local experiment: bypass only cvHin's roundoff-distance estimate.
   * CVODE still integrates the interval and performs its normal error tests. */
  startupSpan = tNext - solverInfo->currentTime;
  if (restarted && cvodeData->config.initStepSize == 0.0 &&
      isfinite(startupSpan) && startupSpan > 0.0 &&
      startupSpan < 2.0 * UNIT_ROUNDOFF * fmax(fabs(solverInfo->currentTime), fabs(tNext)))
  {
    flag = CVodeSetInitStep(cvodeData->cvode_mem, startupSpan);
    if (flag < 0) return -1;
    tinyInitialStep = 1;
    FILTERED_LOG(comp, fmi2OK, LOG_ALL, "TINY_INIT start=%.17g target=%.17g step=%.17g", solverInfo->currentTime, tNext, startupSpan)
  }
'''
    needle='  flag = CVode(cvodeData->cvode_mem,'
    if block.count(needle)!=1:
        raise ValueError('Unexpected integration layout')
    block=block.replace(needle,insertion+needle)
    restoration='''  /* Restore the configured choice even if integration failed.  ReInit keeps
   * optional inputs, so leaving this tiny hint installed would affect later steps. */
  if (tinyInitialStep)
  {
    int restoreFlag = CVodeSetInitStep(cvodeData->cvode_mem, cvodeData->config.initStepSize);
    if (restoreFlag < 0) return -1;
    FILTERED_LOG(comp, fmi2OK, LOG_ALL, "TINY_RESTORE init=%.17g solver_flag=%d", cvodeData->config.initStepSize, flag)
  }
'''
    block=block.replace('  /* Error handling */',restoration+'  /* Error handling */')
    after=before[:start]+block+before[end:]
    source.write_text(after)
    patch=source.parent/'tiny-initial-step.patch'
    # Patch goes outside the source tree so paired-source checks stay precise.
    patch_text=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/cvode_solver.c',tofile='b/cvode_solver.c'))
    return dict(policy='explicit-positive-roundoff-startup-v1',before_sha256=hashlib.sha256(before.encode()).hexdigest(),
                after_sha256=hashlib.sha256(after.encode()).hexdigest(),patch_text=patch_text)
