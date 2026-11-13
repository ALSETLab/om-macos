/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ResetStateStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int ResetStateStamp_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetStateStamp_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetStateStamp_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetStateStamp_inputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetStateStamp_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int ResetStateStamp_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int ResetStateStamp_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int ResetStateStamp_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* y DISCRETE */);
  
  return 0;
}

int ResetStateStamp_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ResetStateStamp_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 12
type: SIMPLE_ASSIGN
$DER.x = 1.0
*/
void ResetStateStamp_eqFunction_12(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,12};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* der(x) STATE_DER */) = 1.0;
  threadData->lastEquationSolved = 12;
}

/*
equation index: 13
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, 0.5, 1.0)
*/
void ResetStateStamp_eqFunction_13(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,13};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 13;
}

/*
equation index: 14
type: WHEN

when {$whenCondition1} then
  $outputAlias_y = time;
end when;
*/
void ResetStateStamp_eqFunction_14(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,14};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* $outputAlias_y DUMMY_STATE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 14;
}

/*
equation index: 15
type: SIMPLE_ASSIGN
y = $outputAlias_y
*/
void ResetStateStamp_eqFunction_15(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,15};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* y DISCRETE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* $outputAlias_y DUMMY_STATE */);
  threadData->lastEquationSolved = 15;
}

/*
equation index: 16
type: WHEN

when {$whenCondition1} then
  $y_der = 1.0;
end when;
*/
void ResetStateStamp_eqFunction_16(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,16};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* $y_der variable */) = 1.0;
  }
  threadData->lastEquationSolved = 16;
}

/*
equation index: 17
type: SIMPLE_ASSIGN
$DER.$outputAlias_y = $y_der
*/
void ResetStateStamp_eqFunction_17(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,17};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* der($outputAlias_y) DUMMY_DER */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* $y_der variable */);
  threadData->lastEquationSolved = 17;
}

/*
equation index: 18
type: WHEN

when {$whenCondition1} then
  reinit(x,  -0.75);
end when;
*/
void ResetStateStamp_eqFunction_18(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,18};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* x STATE(1) */) = -0.75;
    infoStreamPrint(OMC_LOG_EVENTS, 0, "reinit x = %g", (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* x STATE(1) */));
    data->simulationInfo->needToIterate = 1;
  }
  threadData->lastEquationSolved = 18;
}

OMC_DISABLE_OPT
int ResetStateStamp_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  ResetStateStamp_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[7])(DATA*, threadData_t*) = {
    ResetStateStamp_eqFunction_12,
    ResetStateStamp_eqFunction_13,
    ResetStateStamp_eqFunction_14,
    ResetStateStamp_eqFunction_15,
    ResetStateStamp_eqFunction_16,
    ResetStateStamp_eqFunction_17,
    ResetStateStamp_eqFunction_18
  };
  
  for (int id = 0; id < 7; id++) {
    eqFunctions[id](data, threadData);
  }
  data->simulationInfo->discreteCall = 0;
  
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_DAE);
#endif
  return 0;
}


int ResetStateStamp_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

/* forwarded equations */
extern void ResetStateStamp_eqFunction_12(DATA* data, threadData_t *threadData);

static void functionODE_system0(DATA *data, threadData_t *threadData)
{
  static void (*const eqFunctions[1])(DATA*, threadData_t*) = {
    ResetStateStamp_eqFunction_12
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

int ResetStateStamp_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  ResetStateStamp_functionLocalKnownVars(data, threadData);
  functionODE_system0(data, threadData);

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void ResetStateStamp_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {12};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "ResetStateStamp_12jac.h"
#include "ResetStateStamp_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks ResetStateStamp_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  ResetStateStamp_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  ResetStateStamp_initialLinearSystem,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  ResetStateStamp_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  ResetStateStamp_initializeDAEmodeData,
  ResetStateStamp_ODE_DAG,
  ResetStateStamp_functionODE,
  ResetStateStamp_functionAlgebraics,
  ResetStateStamp_functionDAE,
  ResetStateStamp_functionLocalKnownVars,
  ResetStateStamp_input_function,
  ResetStateStamp_input_function_init,
  ResetStateStamp_input_function_updateStartValues,
  ResetStateStamp_data_function,
  ResetStateStamp_output_function,
  ResetStateStamp_setc_function,
  ResetStateStamp_setb_function,
  ResetStateStamp_function_storeDelayed,
  ResetStateStamp_function_storeSpatialDistribution,
  ResetStateStamp_function_initSpatialDistribution,
  ResetStateStamp_updateBoundVariableAttributes,
  ResetStateStamp_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  ResetStateStamp_functionRemovedInitialEquations,
  ResetStateStamp_updateBoundParameters,
  ResetStateStamp_checkForAsserts,
  ResetStateStamp_function_ZeroCrossingsEquations,
  ResetStateStamp_function_ZeroCrossings,
  ResetStateStamp_function_updateRelations,
  ResetStateStamp_zeroCrossingDescription,
  ResetStateStamp_relationDescription,
  ResetStateStamp_function_initSample,
  ResetStateStamp_INDEX_JAC_A,
  ResetStateStamp_INDEX_JAC_ADJ,
  ResetStateStamp_INDEX_JAC_B,
  ResetStateStamp_INDEX_JAC_C,
  ResetStateStamp_INDEX_JAC_D,
  ResetStateStamp_INDEX_JAC_F,
  ResetStateStamp_INDEX_JAC_H,
  ResetStateStamp_initialAnalyticJacobianA,
  ResetStateStamp_initialAnalyticJacobianADJ,
  ResetStateStamp_initialAnalyticJacobianB,
  ResetStateStamp_initialAnalyticJacobianC,
  ResetStateStamp_initialAnalyticJacobianD,
  ResetStateStamp_initialAnalyticJacobianF,
  ResetStateStamp_initialAnalyticJacobianH,
  ResetStateStamp_functionJacA_column,
  ResetStateStamp_functionJacADJ_column,
  ResetStateStamp_functionJacB_column,
  ResetStateStamp_functionJacC_column,
  ResetStateStamp_functionJacD_column,
  ResetStateStamp_functionJacF_column,
  ResetStateStamp_functionJacH_column,
  ResetStateStamp_JacA_DAG,
  ResetStateStamp_linear_model_frame,
  ResetStateStamp_linear_model_datarecovery_frame,
  ResetStateStamp_mayer,
  ResetStateStamp_lagrange,
  ResetStateStamp_getInputVarIndicesInOptimization,
  ResetStateStamp_pickUpBoundsForInputsInOptimization,
  ResetStateStamp_setInputData,
  ResetStateStamp_getTimeGrid,
  ResetStateStamp_symbolicInlineSystem,
  ResetStateStamp_function_initSynchronous,
  ResetStateStamp_function_updateSynchronous,
  ResetStateStamp_function_equationsSynchronous,
  ResetStateStamp_inputNames,
  ResetStateStamp_dataReconciliationInputNames,
  ResetStateStamp_dataReconciliationUnmeasuredVariables,
  ResetStateStamp_read_simulation_info,
  ResetStateStamp_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ResetStateStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetStateStamp-cs-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,15,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,117,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void ResetStateStamp_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &ResetStateStamp_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "ResetStateStamp";
  data->modelData->modelFilePrefix = "ResetStateStamp";
  data->modelData->modelFileName = "ResetStateStamp.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/ResetStateStamp-cs-default";
  data->modelData->modelGUID = "{a7b1217e-6fb7-46d0-a24d-56a26d7d127c}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/ResetStateStamp_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 1;
  data->modelData->nDiscreteReal = 1;
  data->modelData->nVariablesRealArray = 6;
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
  data->modelData->modelDataXml.nEquations = 19;
  data->modelData->nMixedSystems = 0;
  data->modelData->nLinearSystems = 1;
  data->modelData->nNonLinearSystems = 0;
  data->modelData->nStateSets = 0;
  data->modelData->nJacobians = 8;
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

