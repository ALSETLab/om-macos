/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ResetOutputStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"

/* FIXME these defines are ugly and hard to read, why not use direct function pointers instead? */
#define prefixedName_performSimulation ResetOutputStamp_performSimulation
#define prefixedName_updateContinuousSystem ResetOutputStamp_updateContinuousSystem
#include <simulation/solver/perform_simulation.c.inc>

#define prefixedName_performQSSSimulation ResetOutputStamp_performQSSSimulation
#include <simulation/solver/perform_qss_simulation.c.inc>


/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int ResetOutputStamp_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetOutputStamp_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetOutputStamp_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetOutputStamp_inputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetOutputStamp_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int ResetOutputStamp_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetOutputStamp_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int ResetOutputStamp_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* x STATE(1) */);
  data->simulationInfo->outputVars[1] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* y DISCRETE */);
  
  return 0;
}

int ResetOutputStamp_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetOutputStamp_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 6
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, 0.5, 1.0)
*/
void ResetOutputStamp_eqFunction_6(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,6};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 6;
}

/*
equation index: 7
type: WHEN

when {$whenCondition1} then
  y = time;
end when;
*/
void ResetOutputStamp_eqFunction_7(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,7};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* y DISCRETE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 7;
}

/*
equation index: 8
type: SIMPLE_ASSIGN
$DER.x = 1.0
*/
void ResetOutputStamp_eqFunction_8(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,8};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* der(x) STATE_DER */) = 1.0;
  threadData->lastEquationSolved = 8;
}

/*
equation index: 9
type: WHEN

when {$whenCondition1} then
  reinit(x,  -0.75);
end when;
*/
void ResetOutputStamp_eqFunction_9(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,9};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* x STATE(1) */) = -0.75;
    infoStreamPrint(OMC_LOG_EVENTS, 0, "reinit x = %g", (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* x STATE(1) */));
    data->simulationInfo->needToIterate = 1;
  }
  threadData->lastEquationSolved = 9;
}

OMC_DISABLE_OPT
int ResetOutputStamp_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  ResetOutputStamp_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[4])(DATA*, threadData_t*) = {
    ResetOutputStamp_eqFunction_6,
    ResetOutputStamp_eqFunction_7,
    ResetOutputStamp_eqFunction_8,
    ResetOutputStamp_eqFunction_9
  };
  
  for (int id = 0; id < 4; id++) {
    eqFunctions[id](data, threadData);
  }
  data->simulationInfo->discreteCall = 0;
  
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_DAE);
#endif
  return 0;
}


int ResetOutputStamp_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

/* forwarded equations */
extern void ResetOutputStamp_eqFunction_8(DATA* data, threadData_t *threadData);

static void functionODE_system0(DATA *data, threadData_t *threadData)
{
  static void (*const eqFunctions[1])(DATA*, threadData_t*) = {
    ResetOutputStamp_eqFunction_8
  };
  
  if (data->simulationInfo->evalSelection) {
    for (int i = 0; i < data->simulationInfo->evalSelection->n; i++) {
      int id = data->simulationInfo->evalSelection->idx[i];
      eqFunctions[id](data, threadData);
    }
  } else {
    for (int id = 0; id < 1; id++) {
      eqFunctions[id](data, threadData);
    }
  }
}

int ResetOutputStamp_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  ResetOutputStamp_functionLocalKnownVars(data, threadData);
  functionODE_system0(data, threadData);

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void ResetOutputStamp_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {8};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "ResetOutputStamp_12jac.h"
#include "ResetOutputStamp_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks ResetOutputStamp_callback = {
  (int (*)(DATA *, threadData_t *, void *)) ResetOutputStamp_performSimulation,    /* performSimulation */
  (int (*)(DATA *, threadData_t *, void *)) ResetOutputStamp_performQSSSimulation,    /* performQSSSimulation */
  ResetOutputStamp_updateContinuousSystem,    /* updateContinuousSystem */
  ResetOutputStamp_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  NULL,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  ResetOutputStamp_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  ResetOutputStamp_initializeDAEmodeData,
  ResetOutputStamp_ODE_DAG,
  ResetOutputStamp_functionODE,
  ResetOutputStamp_functionAlgebraics,
  ResetOutputStamp_functionDAE,
  ResetOutputStamp_functionLocalKnownVars,
  ResetOutputStamp_input_function,
  ResetOutputStamp_input_function_init,
  ResetOutputStamp_input_function_updateStartValues,
  ResetOutputStamp_data_function,
  ResetOutputStamp_output_function,
  ResetOutputStamp_setc_function,
  ResetOutputStamp_setb_function,
  ResetOutputStamp_function_storeDelayed,
  ResetOutputStamp_function_storeSpatialDistribution,
  ResetOutputStamp_function_initSpatialDistribution,
  ResetOutputStamp_updateBoundVariableAttributes,
  ResetOutputStamp_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  ResetOutputStamp_functionRemovedInitialEquations,
  ResetOutputStamp_updateBoundParameters,
  ResetOutputStamp_checkForAsserts,
  ResetOutputStamp_function_ZeroCrossingsEquations,
  ResetOutputStamp_function_ZeroCrossings,
  ResetOutputStamp_function_updateRelations,
  ResetOutputStamp_zeroCrossingDescription,
  ResetOutputStamp_relationDescription,
  ResetOutputStamp_function_initSample,
  ResetOutputStamp_INDEX_JAC_A,
  ResetOutputStamp_INDEX_JAC_ADJ,
  ResetOutputStamp_INDEX_JAC_B,
  ResetOutputStamp_INDEX_JAC_C,
  ResetOutputStamp_INDEX_JAC_D,
  ResetOutputStamp_INDEX_JAC_F,
  ResetOutputStamp_INDEX_JAC_H,
  ResetOutputStamp_initialAnalyticJacobianA,
  ResetOutputStamp_initialAnalyticJacobianADJ,
  ResetOutputStamp_initialAnalyticJacobianB,
  ResetOutputStamp_initialAnalyticJacobianC,
  ResetOutputStamp_initialAnalyticJacobianD,
  ResetOutputStamp_initialAnalyticJacobianF,
  ResetOutputStamp_initialAnalyticJacobianH,
  ResetOutputStamp_functionJacA_column,
  ResetOutputStamp_functionJacADJ_column,
  ResetOutputStamp_functionJacB_column,
  ResetOutputStamp_functionJacC_column,
  ResetOutputStamp_functionJacD_column,
  ResetOutputStamp_functionJacF_column,
  ResetOutputStamp_functionJacH_column,
  ResetOutputStamp_JacA_DAG,
  ResetOutputStamp_linear_model_frame,
  ResetOutputStamp_linear_model_datarecovery_frame,
  ResetOutputStamp_mayer,
  ResetOutputStamp_lagrange,
  ResetOutputStamp_getInputVarIndicesInOptimization,
  ResetOutputStamp_pickUpBoundsForInputsInOptimization,
  ResetOutputStamp_setInputData,
  ResetOutputStamp_getTimeGrid,
  ResetOutputStamp_symbolicInlineSystem,
  ResetOutputStamp_function_initSynchronous,
  ResetOutputStamp_function_updateSynchronous,
  ResetOutputStamp_function_equationsSynchronous,
  ResetOutputStamp_inputNames,
  ResetOutputStamp_dataReconciliationInputNames,
  ResetOutputStamp_dataReconciliationUnmeasuredVariables,
  NULL,
  NULL,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ResetOutputStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetOutputStamp-native-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,16,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,122,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void ResetOutputStamp_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &ResetOutputStamp_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "ResetOutputStamp";
  data->modelData->modelFilePrefix = "ResetOutputStamp";
  data->modelData->modelFileName = "ResetOutputStamp.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetOutputStamp-native-default";
  data->modelData->modelGUID = "{c7eaf729-1d6f-42cf-ba2a-1ae299f0807f}";
  #if defined(OPENMODELICA_XML_FROM_FILE_AT_RUNTIME)
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  #else
  #if defined(_MSC_VER) /* handle joke compilers */
  {
  /* for MSVC we encode a string like char x[] = {'a', 'b', 'c', '\0'} */
  /* because the string constant limit is 65535 bytes */
  static const char contents_init[] =
    #include "ResetOutputStamp_init.c"
    ;
  static const char contents_info[] =
    #include "ResetOutputStamp_info.c"
    ;
    data->modelData->initXMLData = contents_init;
    data->modelData->modelDataXml.infoXMLData = contents_info;
  }
  #else /* handle real compilers */
  data->modelData->initXMLData =
  #include "ResetOutputStamp_init.c"
    ;
  data->modelData->modelDataXml.infoXMLData =
  #include "ResetOutputStamp_info.c"
    ;
  #endif /* defined(_MSC_VER) */
  #endif /* defined(OPENMODELICA_XML_FROM_FILE_AT_RUNTIME) */
  data->modelData->modelDataXml.fileName = "ResetOutputStamp_info.json";
  data->modelData->resourcesDir = NULL;
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 1;
  data->modelData->nDiscreteReal = 1;
  data->modelData->nVariablesRealArray = 3;
  data->modelData->nVariablesIntegerArray = 0;
  data->modelData->nVariablesBooleanArray = 1;
  data->modelData->nVariablesStringArray = 0;
  data->modelData->nParametersRealArray = 0;
  data->modelData->nParametersIntegerArray = 0;
  data->modelData->nParametersBooleanArray = 0;
  data->modelData->nParametersStringArray = 0;
  data->modelData->nParametersReal = 0;
  data->modelData->nParametersInteger = 0;
  data->modelData->nParametersBoolean = 0;
  data->modelData->nParametersString = 0;
  data->modelData->nAliasRealArray = 0;
  data->modelData->nAliasIntegerArray = 0;
  data->modelData->nAliasBooleanArray = 0;
  data->modelData->nAliasStringArray = 0;
  data->modelData->nInputVars = 0;
  data->modelData->nOutputVars = 2;
  data->modelData->nZeroCrossings = 0;
  data->modelData->nSamples = 1;
  data->modelData->nRelations = 0;
  data->modelData->nMathEvents = 0;
  data->modelData->nExtObjs = 0;
  data->modelData->modelDataXml.modelInfoXmlLength = 0;
  data->modelData->modelDataXml.nFunctions = 0;
  data->modelData->modelDataXml.nProfileBlocks = 0;
  data->modelData->modelDataXml.nEquations = 10;
  data->modelData->nMixedSystems = 0;
  data->modelData->nLinearSystems = 0;
  data->modelData->nNonLinearSystems = 0;
  data->modelData->nStateSets = 0;
  data->modelData->nJacobians = 7;
  data->modelData->nOptimizeConstraints = 0;
  data->modelData->nOptimizeFinalConstraints = 0;
  data->modelData->nDelayExpressions = 0;
  data->modelData->nBaseClocks = 0;
  data->modelData->nSpatialDistributions = 0;
  data->modelData->nSensitivityVars = 0;
  data->modelData->nSensitivityParamVars = 0;
  data->modelData->nSetcVars = 0;
  data->modelData->ndataReconVars = 0;
  data->modelData->nSetbVars = 0;
  data->modelData->nRelatedBoundaryConditions = 0;
  data->modelData->linearizationDumpLanguage = OMC_LINEARIZE_DUMP_LANGUAGE_MODELICA;
}

static int rml_execution_failed()
{
  fflush(NULL);
  fprintf(stderr, "Execution failed!\n");
  fflush(NULL);
  return 1;
}


#if defined(__MINGW32__) || defined(_MSC_VER)

#if !defined(_UNICODE)
#define _UNICODE
#endif
#if !defined(UNICODE)
#define UNICODE
#endif

#include <windows.h>
char** omc_fixWindowsArgv(int argc, wchar_t **wargv)
{
  char** newargv;
  /* Support for non-ASCII characters
  * Read the unicode command line arguments and translate it to char*
  */
  newargv = (char**)malloc(argc*sizeof(char*));
  for (int i = 0; i < argc; i++) {
    newargv[i] = omc_wchar_to_multibyte_str(wargv[i]);
  }
  return newargv;
}

#define OMC_MAIN wmain
#define OMC_CHAR wchar_t
#define OMC_EXPORT __declspec(dllexport) extern

#else
#define omc_fixWindowsArgv(N, A) (A)
#define OMC_MAIN main
#define OMC_CHAR char
#define OMC_EXPORT extern
#endif

#if defined(threadData)
#undef threadData
#endif
/* call the simulation runtime main from our main! */
#if defined(OMC_DLL_MAIN_DEFINE)
OMC_EXPORT int omcDllMain(int argc, OMC_CHAR **argv)
#else
int OMC_MAIN(int argc, OMC_CHAR** argv)
#endif
{
  char** newargv = omc_fixWindowsArgv(argc, argv);
  /*
    Set the error functions to be used for simulation.
    The default value for them is 'functions' version. Change it here to 'simulation' versions
  */
  omc_assert = omc_assert_simulation;
  omc_assert_withEquationIndexes = omc_assert_simulation_withEquationIndexes;

  omc_assert_warning_withEquationIndexes = omc_assert_warning_simulation_withEquationIndexes;
  omc_assert_warning = omc_assert_warning_simulation;
  omc_terminate = omc_terminate_simulation;
  omc_throw = omc_throw_simulation;

  int res;
  DATA data;
  MODEL_DATA modelData;
  SIMULATION_INFO simInfo;
  data.modelData = &modelData;
  data.simulationInfo = &simInfo;
  measure_time_flag = 0;
  compiledInDAEMode = 0;
  compiledWithSymSolver = 0;
  MMC_INIT(0);
  omc_alloc_interface.init();
  {
    MMC_TRY_TOP()
  
    MMC_TRY_STACK()
  
    ResetOutputStamp_setupDataStruc(&data, threadData);
    res = _main_initRuntimeAndSimulation(argc, newargv, &data, threadData);
    if(res == 0) {
      if (omc_flag[FLAG_MOO_OPTIMIZATION]) {
        res = _main_OptimizationRuntime(argc, newargv, &data, threadData);
      } else {
        res = _main_SimulationRuntime(argc, newargv, &data, threadData);
      }
    }
    
    MMC_ELSE()
    rml_execution_failed();
    fprintf(stderr, "Stack overflow detected and was not caught.\nSend us a bug report at https://trac.openmodelica.org/OpenModelica/newticket\n    Include the following trace:\n");
    printStacktraceMessages();
    fflush(NULL);
    return 1;
    MMC_CATCH_STACK()
    
    MMC_CATCH_TOP(return rml_execution_failed());
  }

  fflush(NULL);
  return res;
}

#ifdef __cplusplus
}
#endif


