/* Diagnostic only: public getter calls and temporary vectors, no solver mutation. */
static void time_trace(CVODE_SOLVER *cv, SOLVER_INFO *si,
                       double target, double state, const char *phase, int flag)
{
  realtype tn=0, hl=0, hc=0, internal=state, derivative=0, error=0, weight=0;
  long int steps=0;
  int order=0;
  CVodeGetCurrentTime(cv->cvode_mem, &tn);
  CVodeGetLastStep(cv->cvode_mem, &hl);
  CVodeGetCurrentStep(cv->cvode_mem, &hc);
  CVodeGetNumSteps(cv->cvode_mem, &steps);
  CVodeGetLastOrder(cv->cvode_mem, &order);
  if (steps > 0) {
    N_Vector probe=N_VClone(cv->y);
    CVodeGetDky(cv->cvode_mem, tn, 0, probe); internal=NV_Ith_S(probe,0);
    CVodeGetDky(cv->cvode_mem, tn, 1, probe); derivative=NV_Ith_S(probe,0);
    CVodeGetEstLocalErrors(cv->cvode_mem, probe); error=NV_Ith_S(probe,0);
    CVodeGetErrWeights(cv->cvode_mem, probe); weight=NV_Ith_S(probe,0);
    N_VDestroy(probe);
  }
  fprintf(stderr,"TIME_TRACE,%s,%.17g,%.17g,%.17g,%.17g,%.17g,%ld,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%d\n",
    phase,si->currentTime,target,tn,hl,hc,steps,order,state,internal,derivative,error,weight,flag);
}
