/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ResetOutputStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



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
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* x variable */);
  data->simulationInfo->outputVars[1] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* y DISCRETE */);
  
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
equation index: 8
type: SIMPLE_ASSIGN
$DER.$outputAlias_x = 1.0
*/
void ResetOutputStamp_eqFunction_8(DATA *data, threadData_t *threadData)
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
void ResetOutputStamp_eqFunction_9(DATA *data, threadData_t *threadData)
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
void ResetOutputStamp_eqFunction_10(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,10};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 10;
}

/*
equation index: 11
type: WHEN

when {$whenCondition1} then
  $outputAlias_y = time;
end when;
*/
void ResetOutputStamp_eqFunction_11(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,11};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* $outputAlias_y variable */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 11;
}

/*
equation index: 12
type: SIMPLE_ASSIGN
y = $outputAlias_y
*/
void ResetOutputStamp_eqFunction_12(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,12};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* y DISCRETE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* $outputAlias_y variable */);
  threadData->lastEquationSolved = 12;
}

/*
equation index: 13
type: WHEN

when {$whenCondition1} then
  reinit($outputAlias_x,  -0.75);
end when;
*/
void ResetOutputStamp_eqFunction_13(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,13};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */) = -0.75;
    infoStreamPrint(OMC_LOG_EVENTS, 0, "reinit $outputAlias_x = %g", (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */));
    data->simulationInfo->needToIterate = 1;
  }
  threadData->lastEquationSolved = 13;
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
  static void (*const eqFunctions[6])(DATA*, threadData_t*) = {
    ResetOutputStamp_eqFunction_8,
    ResetOutputStamp_eqFunction_9,
    ResetOutputStamp_eqFunction_10,
    ResetOutputStamp_eqFunction_11,
    ResetOutputStamp_eqFunction_12,
    ResetOutputStamp_eqFunction_13
  };
  
  for (int id = 0; id < 6; id++) {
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
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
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
  ResetOutputStamp_read_simulation_info,
  ResetOutputStamp_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ResetOutputStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetOutputStamp-me-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,16,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,118,_OMC_LIT_RESOURCE_0_dir_data);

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
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetOutputStamp-me-default";
  data->modelData->modelGUID = "{307ad616-a845-4dc2-892b-e229e82abdba}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/ResetOutputStamp_info.json", data->modelData->resourcesDir);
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
  data->modelData->nOutputVars = 2;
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

