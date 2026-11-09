/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ScheduledResetCS_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int ScheduledResetCS_input_function(DATA *data, threadData_t *threadData)
{
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* u variable */) = data->simulationInfo->inputVars[0];
  
  return 0;
}

int ScheduledResetCS_input_function_init(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->inputVars[0] = getStartFromScalarIdx(data->simulationInfo, data->modelData, VAR_TYPE_REAL, VAR_KIND_VARIABLE, 6);
  
  return 0;
}

int ScheduledResetCS_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData, data->modelData->realVarsData[6].dimension.numberOfDimensions == 0, "Handling of array variables not yet implemetned.");
  put_real_element(data->simulationInfo->inputVars[0], 0, &data->modelData->realVarsData[6].attribute.start);
  
  return 0;
}

int ScheduledResetCS_inputNames(DATA *data, char ** names){
  names[0] = (char *) data->modelData->realVarsData[6].info.name;
  
  return 0;
}

int ScheduledResetCS_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int ScheduledResetCS_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int ScheduledResetCS_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int ScheduledResetCS_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[7]] /* x variable */);
  data->simulationInfo->outputVars[1] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[8]] /* y variable */);
  
  return 0;
}

int ScheduledResetCS_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ScheduledResetCS_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 17
type: SIMPLE_ASSIGN
$y_der = u + (-2.0) * $outputAlias_x
*/
void ScheduledResetCS_eqFunction_17(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,17};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* u variable */) + (-2.0) * ((data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1,$y_der) */));
  threadData->lastEquationSolved = 17;
}

/*
equation index: 18
type: SIMPLE_ASSIGN
$DER.$outputAlias_x = $y_der
*/
void ScheduledResetCS_eqFunction_18(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,18};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* der($outputAlias_x) STATE_DER */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */);
  threadData->lastEquationSolved = 18;
}

/*
equation index: 19
type: SIMPLE_ASSIGN
$x_der = $y_der
*/
void ScheduledResetCS_eqFunction_19(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,19};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[4]] /* $x_der variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */);
  threadData->lastEquationSolved = 19;
}

/*
equation index: 20
type: SIMPLE_ASSIGN
$DER.$outputAlias_y = $y_der
*/
void ScheduledResetCS_eqFunction_20(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,20};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* der($outputAlias_y) DUMMY_DER */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */);
  threadData->lastEquationSolved = 20;
}

/*
equation index: 21
type: SIMPLE_ASSIGN
x = $outputAlias_x
*/
void ScheduledResetCS_eqFunction_21(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,21};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[7]] /* x variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1,$y_der) */);
  threadData->lastEquationSolved = 21;
}

/*
equation index: 22
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, eventTime, 10.0)
*/
void ScheduledResetCS_eqFunction_22(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,22};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 22;
}

/*
equation index: 23
type: WHEN

when {$whenCondition1} then
  eventStamp = time;
end when;
*/
void ScheduledResetCS_eqFunction_23(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,23};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[10]] /* eventStamp DISCRETE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 23;
}

/*
equation index: 24
type: WHEN

when {$whenCondition1} then
  eventInput = u;
end when;
*/
void ScheduledResetCS_eqFunction_24(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,24};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[9]] /* eventInput DISCRETE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* u variable */);
  }
  threadData->lastEquationSolved = 24;
}

/*
equation index: 25
type: WHEN

when {$whenCondition1} then
  $outputAlias_eventCount = 1 + pre($outputAlias_eventCount);
end when;
*/
void ScheduledResetCS_eqFunction_25(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,25};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->integerVars[data->simulationInfo->integerVarsIndex[0]] /* $outputAlias_eventCount variable */) = ((modelica_integer) 1) + (data->simulationInfo->integerVarsPre[0] /* $outputAlias_eventCount variable */);
  }
  threadData->lastEquationSolved = 25;
}

/*
equation index: 26
type: SIMPLE_ASSIGN
eventCount = $outputAlias_eventCount
*/
void ScheduledResetCS_eqFunction_26(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,26};
  (data->localData[0]->integerVars[data->simulationInfo->integerVarsIndex[1]] /* eventCount DISCRETE */) = (data->localData[0]->integerVars[data->simulationInfo->integerVarsIndex[0]] /* $outputAlias_eventCount variable */);
  threadData->lastEquationSolved = 26;
}

/*
equation index: 27
type: SIMPLE_ASSIGN
y = $outputAlias_x + 0.25 * u
*/
void ScheduledResetCS_eqFunction_27(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,27};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[8]] /* y variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1,$y_der) */) + (0.25) * ((data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* u variable */));
  threadData->lastEquationSolved = 27;
}

/*
equation index: 28
type: SIMPLE_ASSIGN
$outputAlias_y = y
*/
void ScheduledResetCS_eqFunction_28(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,28};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* $outputAlias_y DUMMY_STATE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[8]] /* y variable */);
  threadData->lastEquationSolved = 28;
}

/*
equation index: 29
type: WHEN

when {$whenCondition1} then
  reinit($outputAlias_x,  -0.75);
end when;
*/
void ScheduledResetCS_eqFunction_29(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,29};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1,$y_der) */) = -0.75;
    infoStreamPrint(OMC_LOG_EVENTS, 0, "reinit $outputAlias_x = %g", (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1,$y_der) */));
    data->simulationInfo->needToIterate = 1;
  }
  threadData->lastEquationSolved = 29;
}

OMC_DISABLE_OPT
int ScheduledResetCS_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  ScheduledResetCS_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[13])(DATA*, threadData_t*) = {
    ScheduledResetCS_eqFunction_17,
    ScheduledResetCS_eqFunction_18,
    ScheduledResetCS_eqFunction_19,
    ScheduledResetCS_eqFunction_20,
    ScheduledResetCS_eqFunction_21,
    ScheduledResetCS_eqFunction_22,
    ScheduledResetCS_eqFunction_23,
    ScheduledResetCS_eqFunction_24,
    ScheduledResetCS_eqFunction_25,
    ScheduledResetCS_eqFunction_26,
    ScheduledResetCS_eqFunction_27,
    ScheduledResetCS_eqFunction_28,
    ScheduledResetCS_eqFunction_29
  };
  
  for (int id = 0; id < 13; id++) {
    eqFunctions[id](data, threadData);
  }
  data->simulationInfo->discreteCall = 0;
  
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_DAE);
#endif
  return 0;
}


int ScheduledResetCS_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

/* forwarded equations */
extern void ScheduledResetCS_eqFunction_17(DATA* data, threadData_t *threadData);
extern void ScheduledResetCS_eqFunction_18(DATA* data, threadData_t *threadData);

static void functionODE_system0(DATA *data, threadData_t *threadData)
{
  static void (*const eqFunctions[2])(DATA*, threadData_t*) = {
    ScheduledResetCS_eqFunction_17,
    ScheduledResetCS_eqFunction_18
  };
  
  if (data->simulationInfo->evalSelection) {
    for (int i = 0; i < data->simulationInfo->evalSelection->n; i++) {
      int id = data->simulationInfo->evalSelection->idx[i];
      eqFunctions[id](data, threadData);
    }
  } else {
    for (int id = 0; id < 2; id++) {
      eqFunctions[id](data, threadData);
    }
  }
}

int ScheduledResetCS_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  ScheduledResetCS_functionLocalKnownVars(data, threadData);
  functionODE_system0(data, threadData);

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void ScheduledResetCS_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {17, 18};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "ScheduledResetCS_12jac.h"
#include "ScheduledResetCS_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks ScheduledResetCS_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  ScheduledResetCS_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  NULL,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  ScheduledResetCS_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  ScheduledResetCS_initializeDAEmodeData,
  ScheduledResetCS_ODE_DAG,
  ScheduledResetCS_functionODE,
  ScheduledResetCS_functionAlgebraics,
  ScheduledResetCS_functionDAE,
  ScheduledResetCS_functionLocalKnownVars,
  ScheduledResetCS_input_function,
  ScheduledResetCS_input_function_init,
  ScheduledResetCS_input_function_updateStartValues,
  ScheduledResetCS_data_function,
  ScheduledResetCS_output_function,
  ScheduledResetCS_setc_function,
  ScheduledResetCS_setb_function,
  ScheduledResetCS_function_storeDelayed,
  ScheduledResetCS_function_storeSpatialDistribution,
  ScheduledResetCS_function_initSpatialDistribution,
  ScheduledResetCS_updateBoundVariableAttributes,
  ScheduledResetCS_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  ScheduledResetCS_functionRemovedInitialEquations,
  ScheduledResetCS_updateBoundParameters,
  ScheduledResetCS_checkForAsserts,
  ScheduledResetCS_function_ZeroCrossingsEquations,
  ScheduledResetCS_function_ZeroCrossings,
  ScheduledResetCS_function_updateRelations,
  ScheduledResetCS_zeroCrossingDescription,
  ScheduledResetCS_relationDescription,
  ScheduledResetCS_function_initSample,
  ScheduledResetCS_INDEX_JAC_A,
  ScheduledResetCS_INDEX_JAC_ADJ,
  ScheduledResetCS_INDEX_JAC_B,
  ScheduledResetCS_INDEX_JAC_C,
  ScheduledResetCS_INDEX_JAC_D,
  ScheduledResetCS_INDEX_JAC_F,
  ScheduledResetCS_INDEX_JAC_H,
  ScheduledResetCS_initialAnalyticJacobianA,
  ScheduledResetCS_initialAnalyticJacobianADJ,
  ScheduledResetCS_initialAnalyticJacobianB,
  ScheduledResetCS_initialAnalyticJacobianC,
  ScheduledResetCS_initialAnalyticJacobianD,
  ScheduledResetCS_initialAnalyticJacobianF,
  ScheduledResetCS_initialAnalyticJacobianH,
  ScheduledResetCS_functionJacA_column,
  ScheduledResetCS_functionJacADJ_column,
  ScheduledResetCS_functionJacB_column,
  ScheduledResetCS_functionJacC_column,
  ScheduledResetCS_functionJacD_column,
  ScheduledResetCS_functionJacF_column,
  ScheduledResetCS_functionJacH_column,
  ScheduledResetCS_JacA_DAG,
  ScheduledResetCS_linear_model_frame,
  ScheduledResetCS_linear_model_datarecovery_frame,
  ScheduledResetCS_mayer,
  ScheduledResetCS_lagrange,
  ScheduledResetCS_getInputVarIndicesInOptimization,
  ScheduledResetCS_pickUpBoundsForInputsInOptimization,
  ScheduledResetCS_setInputData,
  ScheduledResetCS_getTimeGrid,
  ScheduledResetCS_symbolicInlineSystem,
  ScheduledResetCS_function_initSynchronous,
  ScheduledResetCS_function_updateSynchronous,
  ScheduledResetCS_function_equationsSynchronous,
  ScheduledResetCS_inputNames,
  ScheduledResetCS_dataReconciliationInputNames,
  ScheduledResetCS_dataReconciliationUnmeasuredVariables,
  ScheduledResetCS_read_simulation_info,
  ScheduledResetCS_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ScheduledResetCS"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-scheduled-event-build-20261109-01/matrix-04/export"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,16,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,91,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void ScheduledResetCS_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &ScheduledResetCS_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "ScheduledResetCS";
  data->modelData->modelFilePrefix = "ScheduledResetCS";
  data->modelData->modelFileName = "ScheduledResetCS.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-scheduled-event-build-20261109-01/matrix-04/export";
  data->modelData->modelGUID = "{26a9c22d-3766-44b1-af42-a362c658e774}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/ScheduledResetCS_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 1;
  data->modelData->nDiscreteReal = 2;
  data->modelData->nVariablesRealArray = 11;
  data->modelData->nVariablesIntegerArray = 2;
  data->modelData->nVariablesBooleanArray = 1;
  data->modelData->nVariablesStringArray = 0;
  data->modelData->nParametersRealArray = 1;
  data->modelData->nParametersIntegerArray = 0;
  data->modelData->nParametersBooleanArray = 0;
  data->modelData->nParametersStringArray = 0;
  data->modelData->nParametersReal = 1;
  data->modelData->nParametersInteger = 0;
  data->modelData->nParametersBoolean = 0;
  data->modelData->nParametersString = 0;
  data->modelData->nAliasRealArray = 0;
  data->modelData->nAliasIntegerArray = 0;
  data->modelData->nAliasBooleanArray = 0;
  data->modelData->nAliasStringArray = 0;
  data->modelData->nInputVars = 1;
  data->modelData->nOutputVars = 3;
  data->modelData->nZeroCrossings = 0;
  data->modelData->nSamples = 1;
  data->modelData->nRelations = 0;
  data->modelData->nMathEvents = 0;
  data->modelData->nExtObjs = 0;
  data->modelData->modelDataXml.modelInfoXmlLength = 0;
  data->modelData->modelDataXml.nFunctions = 0;
  data->modelData->modelDataXml.nProfileBlocks = 0;
  data->modelData->modelDataXml.nEquations = 30;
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

