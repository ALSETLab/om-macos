/* Diagnostic only: public CVODE getters do not alter integration state. */
static void held_trace(CVODE_SOLVER *cvodeData, SOLVER_INFO *solverInfo,
                       double target, double state, const char *phase, int flag)
{
  double tn=0, hl=0, hc=0;
  long int ns=0, nf=0, ne=0;
  int ql=0, qc=0;
  double local_error=0, error_weight=0;
  CVodeGetCurrentTime(cvodeData->cvode_mem, &tn);
  CVodeGetLastStep(cvodeData->cvode_mem, &hl);
  CVodeGetCurrentStep(cvodeData->cvode_mem, &hc);
  CVodeGetNumSteps(cvodeData->cvode_mem, &ns);
  CVodeGetNumRhsEvals(cvodeData->cvode_mem, &nf);
  CVodeGetNumErrTestFails(cvodeData->cvode_mem, &ne);
  CVodeGetLastOrder(cvodeData->cvode_mem, &ql);
  CVodeGetCurrentOrder(cvodeData->cvode_mem, &qc);
  if (ns > 0) {
    N_Vector diagnostic = N_VClone(cvodeData->y);
    CVodeGetEstLocalErrors(cvodeData->cvode_mem, diagnostic);
    local_error = NV_Ith_S(diagnostic, 0);
    CVodeGetErrWeights(cvodeData->cvode_mem, diagnostic);
    error_weight = NV_Ith_S(diagnostic, 0);
    N_VDestroy(diagnostic);
  }
  fprintf(stderr, "HELD_TRACE,%s,%.17g,%.17g,%.17g,%.17g,%.17g,%ld,%ld,%ld,%d,%d,%.17g,%d,%d,%.17g,%.17g\n",
          phase, solverInfo->currentTime, target, tn, hl, hc, ns, nf, ne, ql, qc, state, solverInfo->didEventStep, flag, local_error, error_weight);
}
