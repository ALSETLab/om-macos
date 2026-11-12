/* Standalone physical-time RHS/root mapping diagnostic; SUNDIALS 5.4.0 API. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <cvode/cvode.h>
#include <cvode/cvode_ls.h>
#include <nvector/nvector_serial.h>
#include <sunmatrix/sunmatrix_dense.h>
#include <sunlinsol/sunlinsol_dense.h>
typedef struct { double epoch, input, root; int rhs_calls, root_calls, absolute, local_root; } Context;
static int rhs(realtype tau,N_Vector y,N_Vector dy,void *user) {
  Context *p=user;double physical=p->absolute?tau:p->epoch+tau;p->rhs_calls++;
  NV_Ith_S(dy,0)=1.+physical/1024.+p->input;
  return 0;
}
static int roots(realtype tau,N_Vector y,realtype *g,void *user) {
  Context *p=user;double physical=p->absolute?tau:p->epoch+tau;p->root_calls++;
  g[0]=p->local_root?tau-(p->root-p->epoch):physical-p->root;
  fprintf(stderr,"ROOT_EVAL,%.17g,%.17g,%.17g\n",tau,physical,g[0]);return 0;
}
static void check(int flag) {if(flag<0){fprintf(stderr,"CVODE flag=%d\n",flag);exit(2);}}
int main(int argc,char **argv) {
  if(argc!=4)return 2;
  double start=strtod(argv[1],NULL),t=0.;int enable=atoi(argv[2]);int mode=atoi(argv[3]);Context p={start,1.,start+.03125,0,0,mode==0,mode==2};
  N_Vector y=N_VNew_Serial(1);NV_Ith_S(y,0)=.5;
  void *cv=CVodeCreate(CV_BDF);if(!cv)return 2;
  check(CVodeInit(cv,rhs,p.absolute?start:0.,y));check(CVodeSetUserData(cv,&p));check(CVodeSStolerances(cv,1e-12,1e-12));
  SUNMatrix m=SUNDenseMatrix(1,1);SUNLinearSolver ls=SUNLinSol_Dense(y,m);check(CVodeSetLinearSolver(cv,ls,m));
  if(enable)check(CVodeRootInit(cv,1,roots));
  printf("phase,physical,local,state,flag,rhs_calls,root_calls\n");
  for(int segment=0;segment<2;segment++) {
    double target=start+(segment==0?.0625:.125);
    if(segment){p.epoch=start+.0625;p.input=-1.;check(CVodeReInit(cv,p.absolute?p.epoch:0.,y));if(enable)check(CVodeRootInit(cv,0,NULL));}
    check(CVodeSetStopTime(cv,(p.absolute?target:target-p.epoch)));
    int flag;
    do {
      flag=CVode(cv,(p.absolute?target:target-p.epoch),y,&t,CV_NORMAL);check(flag);
      printf("%d,%.17g,%.17g,%.17g,%d,%d,%d\n",segment,p.absolute?t:p.epoch+t,t,NV_Ith_S(y,0),flag,p.rhs_calls,p.root_calls);
    } while(flag==CV_ROOT_RETURN);
  }
  CVodeFree(&cv);SUNLinSolFree(ls);SUNMatDestroy(m);N_VDestroy(y);return 0;
}
