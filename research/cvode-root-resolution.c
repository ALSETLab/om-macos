/* Standalone clock/root-coordinate boundary probe for pinned SUNDIALS 5.4.0. */
#include <stdio.h>
#include <stdlib.h>
#include <cvode/cvode.h>
#include <cvode/cvode_ls.h>
#include <nvector/nvector_serial.h>
#include <sunmatrix/sunmatrix_dense.h>
#include <sunlinsol/sunlinsol_dense.h>
typedef struct {double origin,target,state_target;int elapsed,kind,root_calls;} Context;
static int rhs(realtype t,N_Vector y,N_Vector dy,void *user) {NV_Ith_S(dy,0)=1.;return 0;}
static int roots(realtype t,N_Vector y,realtype *g,void *user) {
  Context *p=user;double physical=p->elapsed?p->origin+t:t;
  double gt=physical-p->target,gs=NV_Ith_S(y,0)-p->state_target;
  g[0]=p->kind==0?gt:p->kind==1?gs:gt+gs;p->root_calls++;
  fprintf(stderr,"ROOT_EVAL,%.17g,%.17g,%.17g,%.17g\n",t,physical,NV_Ith_S(y,0),g[0]);return 0;
}
static void check(int flag) {if(flag<0){fprintf(stderr,"SETUP_ERROR,%d\n",flag);exit(2);}}
int main(int argc,char **argv) {
  if(argc!=5)return 2;
  double start=strtod(argv[1],NULL),offset=strtod(argv[4],NULL),end=start+.125;
  Context p={start,start+offset,.5+((start+offset)-start),atoi(argv[2]),atoi(argv[3]),0};
  N_Vector y=N_VNew_Serial(1);NV_Ith_S(y,0)=.5;void *cv=CVodeCreate(CV_BDF);if(!cv)return 2;
  check(CVodeInit(cv,rhs,p.elapsed?0.:start,y));check(CVodeSetUserData(cv,&p));check(CVodeSStolerances(cv,1e-12,1e-12));
  SUNMatrix matrix=SUNDenseMatrix(1,1);SUNLinearSolver linear=SUNLinSol_Dense(y,matrix);check(CVodeSetLinearSolver(cv,linear,matrix));
  check(CVodeRootInit(cv,1,roots));check(CVodeSetStopTime(cv,p.elapsed?end-start:end));
  printf("call,returned,physical,x,flag,steps,internal_time,last_step,root_calls\n");
  double returned=p.elapsed?0.:start;int flag=0,calls=0,result=0;
  do {
    flag=CVode(cv,p.elapsed?end-start:end,y,&returned,CV_NORMAL);
    realtype internal=0,h=0;long steps=0;CVodeGetCurrentTime(cv,&internal);CVodeGetLastStep(cv,&h);CVodeGetNumSteps(cv,&steps);
    printf("%d,%.17g,%.17g,%.17g,%d,%ld,%.17g,%.17g,%d\n",++calls,returned,p.elapsed?start+returned:returned,NV_Ith_S(y,0),flag,steps,internal,h,p.root_calls);
    fflush(stdout);
    if(flag<0){fprintf(stderr,"SOLVER_ERROR,%d\n",flag);result=2;break;}
    if(calls>=4 && flag==CV_ROOT_RETURN){fprintf(stderr,"TOO_MANY_ROOTS\n");result=3;break;}
  } while(flag==CV_ROOT_RETURN);
  CVodeFree(&cv);SUNLinSolFree(linear);SUNMatDestroy(matrix);N_VDestroy(y);return result;
}
