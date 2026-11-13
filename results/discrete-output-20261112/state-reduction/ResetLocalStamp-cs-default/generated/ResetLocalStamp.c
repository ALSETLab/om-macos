/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ResetLocalStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int ResetLocalStamp_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetLocalStamp_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetLocalStamp_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetLocalStamp_inputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetLocalStamp_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int ResetLocalStamp_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetLocalStamp_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int ResetLocalStamp_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* x variable */);
  
  return 0;
}

int ResetLocalStamp_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetLocalStamp_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 8
type: SIMPLE_ASSIGN
$DER.$outputAlias_x = 1.0
*/
void ResetLocalStamp_eqFunction_8(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,8};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* der($outputAlias_x) STATE_DER */) = 1.0;
  threadData->lastEquationSolved = 8;
}

/*
equation index: 9
type: SIMPLE_ASSIGN
x = $outputAlias_x
*/
void ResetLocalStamp_eqFunction_9(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,9};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* x variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */);
  threadData->lastEquationSolved = 9;
}

/*
equation index: 10
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, 0.5, 1.0)
*/
void ResetLocalStamp_eqFunction_10(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,10};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 10;
}

/*
equation index: 11
type: WHEN

when {$whenCondition1} then
  y = time;
end when;
*/
void ResetLocalStamp_eqFunction_11(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,11};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* y DISCRETE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 11;
}

/*
equation index: 12
type: WHEN

when {$whenCondition1} then
  reinit($outputAlias_x,  -0.75);
end when;
*/
void ResetLocalStamp_eqFunction_12(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,12};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */) = -0.75;
    infoStreamPrint(OMC_LOG_EVENTS, 0, "reinit $outputAlias_x = %g", (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */));
    data->simulationInfo->needToIterate = 1;
  }
  threadData->lastEquationSolved = 12;
}

OMC_DISABLE_OPT
int ResetLocalStamp_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  ResetLocalStamp_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[5])(DATA*, threadData_t*) = {
    ResetLocalStamp_eqFunction_8,
    ResetLocalStamp_eqFunction_9,
    ResetLocalStamp_eqFunction_10,
    ResetLocalStamp_eqFunction_11,
    ResetLocalStamp_eqFunction_12
  };
  
  for (int id = 0; id < 5; id++) {
    eqFunctions[id](data, threadData);
  }
  data->simulationInfo->discreteCall = 0;
  
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_DAE);
#endif
  return 0;
}


int ResetLocalStamp_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

/* forwarded equations */
extern void ResetLocalStamp_eqFunction_8(DATA* data, threadData_t *threadData);

static void functionODE_system0(DATA *data, threadData_t *threadData)
{
  static void (*const eqFunctions[1])(DATA*, threadData_t*) = {
    ResetLocalStamp_eqFunction_8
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

int ResetLocalStamp_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  ResetLocalStamp_functionLocalKnownVars(data, threadData);
  functionODE_system0(data, threadData);

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void ResetLocalStamp_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {8};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "ResetLocalStamp_12jac.h"
#include "ResetLocalStamp_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks ResetLocalStamp_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  ResetLocalStamp_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  NULL,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  ResetLocalStamp_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  ResetLocalStamp_initializeDAEmodeData,
  ResetLocalStamp_ODE_DAG,
  ResetLocalStamp_functionODE,
  ResetLocalStamp_functionAlgebraics,
  ResetLocalStamp_functionDAE,
  ResetLocalStamp_functionLocalKnownVars,
  ResetLocalStamp_input_function,
  ResetLocalStamp_input_function_init,
  ResetLocalStamp_input_function_updateStartValues,
  ResetLocalStamp_data_function,
  ResetLocalStamp_output_function,
  ResetLocalStamp_setc_function,
  ResetLocalStamp_setb_function,
  ResetLocalStamp_function_storeDelayed,
  ResetLocalStamp_function_storeSpatialDistribution,
  ResetLocalStamp_function_initSpatialDistribution,
  ResetLocalStamp_updateBoundVariableAttributes,
  ResetLocalStamp_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  ResetLocalStamp_functionRemovedInitialEquations,
  ResetLocalStamp_updateBoundParameters,
  ResetLocalStamp_checkForAsserts,
  ResetLocalStamp_function_ZeroCrossingsEquations,
  ResetLocalStamp_function_ZeroCrossings,
  ResetLocalStamp_function_updateRelations,
  ResetLocalStamp_zeroCrossingDescription,
  ResetLocalStamp_relationDescription,
  ResetLocalStamp_function_initSample,
  ResetLocalStamp_INDEX_JAC_A,
  ResetLocalStamp_INDEX_JAC_ADJ,
  ResetLocalStamp_INDEX_JAC_B,
  ResetLocalStamp_INDEX_JAC_C,
  ResetLocalStamp_INDEX_JAC_D,
  ResetLocalStamp_INDEX_JAC_F,
  ResetLocalStamp_INDEX_JAC_H,
  ResetLocalStamp_initialAnalyticJacobianA,
  ResetLocalStamp_initialAnalyticJacobianADJ,
  ResetLocalStamp_initialAnalyticJacobianB,
  ResetLocalStamp_initialAnalyticJacobianC,
  ResetLocalStamp_initialAnalyticJacobianD,
  ResetLocalStamp_initialAnalyticJacobianF,
  ResetLocalStamp_initialAnalyticJacobianH,
  ResetLocalStamp_functionJacA_column,
  ResetLocalStamp_functionJacADJ_column,
  ResetLocalStamp_functionJacB_column,
  ResetLocalStamp_functionJacC_column,
  ResetLocalStamp_functionJacD_column,
  ResetLocalStamp_functionJacF_column,
  ResetLocalStamp_functionJacH_column,
  ResetLocalStamp_JacA_DAG,
  ResetLocalStamp_linear_model_frame,
  ResetLocalStamp_linear_model_datarecovery_frame,
  ResetLocalStamp_mayer,
  ResetLocalStamp_lagrange,
  ResetLocalStamp_getInputVarIndicesInOptimization,
  ResetLocalStamp_pickUpBoundsForInputsInOptimization,
  ResetLocalStamp_setInputData,
  ResetLocalStamp_getTimeGrid,
  ResetLocalStamp_symbolicInlineSystem,
  ResetLocalStamp_function_initSynchronous,
  ResetLocalStamp_function_updateSynchronous,
  ResetLocalStamp_function_equationsSynchronous,
  ResetLocalStamp_inputNames,
  ResetLocalStamp_dataReconciliationInputNames,
  ResetLocalStamp_dataReconciliationUnmeasuredVariables,
  ResetLocalStamp_read_simulation_info,
  ResetLocalStamp_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ResetLocalStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetLocalStamp-cs-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,15,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,117,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void ResetLocalStamp_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &ResetLocalStamp_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "ResetLocalStamp";
  data->modelData->modelFilePrefix = "ResetLocalStamp";
  data->modelData->modelFileName = "ResetLocalStamp.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetLocalStamp-cs-default";
  data->modelData->modelGUID = "{7b08d048-eda0-4e4a-a6dd-1d7c2b59c0d6}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/ResetLocalStamp_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 1;
  data->modelData->nDiscreteReal = 1;
  data->modelData->nVariablesRealArray = 5;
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
  data->modelData->nOutputVars = 1;
  data->modelData->nZeroCrossings = 0;
  data->modelData->nSamples = 1;
  data->modelData->nRelations = 0;
  data->modelData->nMathEvents = 0;
  data->modelData->nExtObjs = 0;
  data->modelData->modelDataXml.modelInfoXmlLength = 0;
  data->modelData->modelDataXml.nFunctions = 0;
  data->modelData->modelDataXml.nProfileBlocks = 0;
  data->modelData->modelDataXml.nEquations = 14;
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

