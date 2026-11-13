/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "DiscreteStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int DiscreteStamp_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int DiscreteStamp_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int DiscreteStamp_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int DiscreteStamp_inputNames(DATA *data, char ** names){
  
  return 0;
}

int DiscreteStamp_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int DiscreteStamp_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int DiscreteStamp_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int DiscreteStamp_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* y DISCRETE */);
  
  return 0;
}

int DiscreteStamp_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int DiscreteStamp_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 10
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, 0.5, 1.0)
*/
void DiscreteStamp_eqFunction_10(DATA *data, threadData_t *threadData)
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
void DiscreteStamp_eqFunction_11(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,11};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* $outputAlias_y DUMMY_STATE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 11;
}

/*
equation index: 12
type: SIMPLE_ASSIGN
y = $outputAlias_y
*/
void DiscreteStamp_eqFunction_12(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,12};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* y DISCRETE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* $outputAlias_y DUMMY_STATE */);
  threadData->lastEquationSolved = 12;
}

/*
equation index: 13
type: WHEN

when {$whenCondition1} then
  $y_der = 1.0;
end when;
*/
void DiscreteStamp_eqFunction_13(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,13};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* $y_der variable */) = 1.0;
  }
  threadData->lastEquationSolved = 13;
}

/*
equation index: 14
type: SIMPLE_ASSIGN
$DER.$outputAlias_y = $y_der
*/
void DiscreteStamp_eqFunction_14(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,14};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* der($outputAlias_y) DUMMY_DER */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* $y_der variable */);
  threadData->lastEquationSolved = 14;
}

OMC_DISABLE_OPT
int DiscreteStamp_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  DiscreteStamp_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[5])(DATA*, threadData_t*) = {
    DiscreteStamp_eqFunction_10,
    DiscreteStamp_eqFunction_11,
    DiscreteStamp_eqFunction_12,
    DiscreteStamp_eqFunction_13,
    DiscreteStamp_eqFunction_14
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


int DiscreteStamp_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


int DiscreteStamp_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  DiscreteStamp_functionLocalKnownVars(data, threadData);
  /* no ODE systems */

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void DiscreteStamp_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "DiscreteStamp_12jac.h"
#include "DiscreteStamp_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks DiscreteStamp_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  DiscreteStamp_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  DiscreteStamp_initialLinearSystem,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  DiscreteStamp_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  DiscreteStamp_initializeDAEmodeData,
  DiscreteStamp_ODE_DAG,
  DiscreteStamp_functionODE,
  DiscreteStamp_functionAlgebraics,
  DiscreteStamp_functionDAE,
  DiscreteStamp_functionLocalKnownVars,
  DiscreteStamp_input_function,
  DiscreteStamp_input_function_init,
  DiscreteStamp_input_function_updateStartValues,
  DiscreteStamp_data_function,
  DiscreteStamp_output_function,
  DiscreteStamp_setc_function,
  DiscreteStamp_setb_function,
  DiscreteStamp_function_storeDelayed,
  DiscreteStamp_function_storeSpatialDistribution,
  DiscreteStamp_function_initSpatialDistribution,
  DiscreteStamp_updateBoundVariableAttributes,
  DiscreteStamp_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  DiscreteStamp_functionRemovedInitialEquations,
  DiscreteStamp_updateBoundParameters,
  DiscreteStamp_checkForAsserts,
  DiscreteStamp_function_ZeroCrossingsEquations,
  DiscreteStamp_function_ZeroCrossings,
  DiscreteStamp_function_updateRelations,
  DiscreteStamp_zeroCrossingDescription,
  DiscreteStamp_relationDescription,
  DiscreteStamp_function_initSample,
  DiscreteStamp_INDEX_JAC_A,
  DiscreteStamp_INDEX_JAC_ADJ,
  DiscreteStamp_INDEX_JAC_B,
  DiscreteStamp_INDEX_JAC_C,
  DiscreteStamp_INDEX_JAC_D,
  DiscreteStamp_INDEX_JAC_F,
  DiscreteStamp_INDEX_JAC_H,
  DiscreteStamp_initialAnalyticJacobianA,
  DiscreteStamp_initialAnalyticJacobianADJ,
  DiscreteStamp_initialAnalyticJacobianB,
  DiscreteStamp_initialAnalyticJacobianC,
  DiscreteStamp_initialAnalyticJacobianD,
  DiscreteStamp_initialAnalyticJacobianF,
  DiscreteStamp_initialAnalyticJacobianH,
  DiscreteStamp_functionJacA_column,
  DiscreteStamp_functionJacADJ_column,
  DiscreteStamp_functionJacB_column,
  DiscreteStamp_functionJacC_column,
  DiscreteStamp_functionJacD_column,
  DiscreteStamp_functionJacF_column,
  DiscreteStamp_functionJacH_column,
  DiscreteStamp_JacA_DAG,
  DiscreteStamp_linear_model_frame,
  DiscreteStamp_linear_model_datarecovery_frame,
  DiscreteStamp_mayer,
  DiscreteStamp_lagrange,
  DiscreteStamp_getInputVarIndicesInOptimization,
  DiscreteStamp_pickUpBoundsForInputsInOptimization,
  DiscreteStamp_setInputData,
  DiscreteStamp_getTimeGrid,
  DiscreteStamp_symbolicInlineSystem,
  DiscreteStamp_function_initSynchronous,
  DiscreteStamp_function_updateSynchronous,
  DiscreteStamp_function_equationsSynchronous,
  DiscreteStamp_inputNames,
  DiscreteStamp_dataReconciliationInputNames,
  DiscreteStamp_dataReconciliationUnmeasuredVariables,
  DiscreteStamp_read_simulation_info,
  DiscreteStamp_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "DiscreteStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/matrix/DiscreteStamp-cs-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,13,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,106,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void DiscreteStamp_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &DiscreteStamp_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "DiscreteStamp";
  data->modelData->modelFilePrefix = "DiscreteStamp";
  data->modelData->modelFileName = "DiscreteStamp.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/matrix/DiscreteStamp-cs-default";
  data->modelData->modelGUID = "{b6de2063-1474-40f6-a12d-1b28ae5ac278}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/DiscreteStamp_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 0;
  data->modelData->nDiscreteReal = 1;
  data->modelData->nVariablesRealArray = 4;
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
  data->modelData->modelDataXml.nEquations = 15;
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

