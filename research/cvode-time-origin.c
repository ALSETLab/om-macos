/* Standalone scalar diagnostic using the packaged SUNDIALS CVODE API. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <cvode/cvode.h>
#include <cvode/cvode_ls.h>
#include <nvector/nvector_serial.h>
#include <sunmatrix/sunmatrix_dense.h>
#include <sunlinsol/sunlinsol_dense.h>
typedef struct { double slope, input; } Parameters;
static int rhs(realtype t,N_Vector y,N_Vector dy,void *user) {
  Parameters *p=(Parameters*)user;
  NV_Ith_S(dy,0)=p->slope*p->input;
  return 0;
}
static void check(int flag,const char *name) {
  if(flag<0) {fprintf(stderr,"%s failed: %d\n",name,flag);exit(2);}
}
int main(int argc,char **argv) {
  if(argc!=5)return 2;
  double start=strtod(argv[1],NULL),slope=strtod(argv[2],NULL);
  int first=atoi(argv[4]),count=strcmp(argv[3],"constant_single")==0?1:strcmp(argv[3],"constant_split")==0?2:3;
  double q=ldexp(1.0,-42),point=start,tret=start;
  double ends[3]={start+first*q,start+32*q,start+.125};
  double inputs[3]={1.,strcmp(argv[3],"replay")==0?-1.:1.,0.};
  if(count==1)ends[0]=start+32*q;
  Parameters p={slope,1.};
  N_Vector y=N_VNew_Serial(1),atol=N_VNew_Serial(1);
  NV_Ith_S(y,0)=.5;NV_Ith_S(atol,0)=1e-12;
  void *cv=CVodeCreate(CV_BDF);
  if(!cv)return 2;
  check(CVodeInit(cv,rhs,start,y),"CVodeInit");
  check(CVodeSetUserData(cv,&p),"CVodeSetUserData");
  check(CVodeSVtolerances(cv,1e-12,atol),"CVodeSVtolerances");
  SUNMatrix matrix=SUNDenseMatrix(1,1);
  SUNLinearSolver linear=SUNLinSol_Dense(y,matrix);
  check(CVodeSetLinearSolver(cv,linear,matrix),"CVodeSetLinearSolver");
  check(CVodeSetMaxOrd(cv,5),"CVodeSetMaxOrd");
  check(CVodeSetMaxNonlinIters(cv,5),"CVodeSetMaxNonlinIters");
  check(CVodeSetMaxConvFails(cv,10),"CVodeSetMaxConvFails");
  check(CVodeSetMaxErrTestFails(cv,100),"CVodeSetMaxErrTestFails");
  check(CVodeSetMaxNumSteps(cv,1000),"CVodeSetMaxNumSteps");
  printf("point,end,u,x\n%.17g,%.17g,1,%.17g\n",point,point,NV_Ith_S(y,0));
  for(int i=0;i<count;i++) {
    int restart=i==0 || p.input!=inputs[i];p.input=inputs[i];
    if(restart)check(CVodeReInit(cv,point,y),"CVodeReInit");
    check(CVodeSetStopTime(cv,ends[i]),"CVodeSetStopTime");
    int flag=CVode(cv,ends[i],y,&tret,CV_NORMAL);
    realtype tn=0,h=0;long steps=0;
    CVodeGetCurrentTime(cv,&tn);CVodeGetLastStep(cv,&h);CVodeGetNumSteps(cv,&steps);
    fprintf(stderr,"NATIVE_TRACE,start=%.17g,target=%.17g,returned=%.17g,tn=%.17g,h=%.17g,steps=%ld,flag=%d\n",point,ends[i],tret,tn,h,steps,flag);
    check(flag,"CVode");
    printf("%.17g,%.17g,%.17g,%.17g\n",point,ends[i],p.input,NV_Ith_S(y,0));
    point=ends[i];
  }
  CVodeFree(&cv);SUNLinSolFree(linear);SUNMatDestroy(matrix);N_VDestroy(atol);N_VDestroy(y);
  return 0;
}
