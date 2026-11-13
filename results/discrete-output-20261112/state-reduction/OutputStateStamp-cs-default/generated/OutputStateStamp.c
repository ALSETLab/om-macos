/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "OutputStateStamp_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int OutputStateStamp_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int OutputStateStamp_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int OutputStateStamp_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int OutputStateStamp_inputNames(DATA *data, char ** names){
  
  return 0;
}

int OutputStateStamp_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int OutputStateStamp_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int OutputStateStamp_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int OutputStateStamp_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* x variable */);
  data->simulationInfo->outputVars[1] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[7]] /* y DISCRETE */);
  
  return 0;
}

int OutputStateStamp_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int OutputStateStamp_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 14
type: SIMPLE_ASSIGN
$DER.$outputAlias_x = 1.0
*/
void OutputStateStamp_eqFunction_14(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,14};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* der($outputAlias_x) STATE_DER */) = 1.0;
  threadData->lastEquationSolved = 14;
}

/*
equation index: 15
type: SIMPLE_ASSIGN
x = $outputAlias_x
*/
void OutputStateStamp_eqFunction_15(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,15};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[6]] /* x variable */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* $outputAlias_x STATE(1) */);
  threadData->lastEquationSolved = 15;
}

/*
equation index: 16
type: SIMPLE_ASSIGN
$whenCondition1 = sample(1, 0.5, 1.0)
*/
void OutputStateStamp_eqFunction_16(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,16};
  (data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) = data->simulationInfo->samples[0];
  threadData->lastEquationSolved = 16;
}

/*
equation index: 17
type: WHEN

when {$whenCondition1} then
  $outputAlias_y = time;
end when;
*/
void OutputStateStamp_eqFunction_17(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,17};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* $outputAlias_y DUMMY_STATE */) = data->localData[0]->timeValue;
  }
  threadData->lastEquationSolved = 17;
}

/*
equation index: 18
type: SIMPLE_ASSIGN
y = $outputAlias_y
*/
void OutputStateStamp_eqFunction_18(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,18};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[7]] /* y DISCRETE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* $outputAlias_y DUMMY_STATE */);
  threadData->lastEquationSolved = 18;
}

/*
equation index: 19
type: WHEN

when {$whenCondition1} then
  $y_der = 1.0;
end when;
*/
void OutputStateStamp_eqFunction_19(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,19};
  if(((data->localData[0]->booleanVars[data->simulationInfo->booleanVarsIndex[0]] /* $whenCondition1 DISCRETE */) && !(data->simulationInfo->booleanVarsPre[0] /* $whenCondition1 DISCRETE */) /* edge */))
  {
    (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */) = 1.0;
  }
  threadData->lastEquationSolved = 19;
}

/*
equation index: 20
type: SIMPLE_ASSIGN
$DER.$outputAlias_y = $y_der
*/
void OutputStateStamp_eqFunction_20(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,20};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* der($outputAlias_y) DUMMY_DER */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[5]] /* $y_der variable */);
  threadData->lastEquationSolved = 20;
}

OMC_DISABLE_OPT
int OutputStateStamp_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  OutputStateStamp_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[7])(DATA*, threadData_t*) = {
    OutputStateStamp_eqFunction_14,
    OutputStateStamp_eqFunction_15,
    OutputStateStamp_eqFunction_16,
    OutputStateStamp_eqFunction_17,
    OutputStateStamp_eqFunction_18,
    OutputStateStamp_eqFunction_19,
    OutputStateStamp_eqFunction_20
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


int OutputStateStamp_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

/* forwarded equations */
extern void OutputStateStamp_eqFunction_14(DATA* data, threadData_t *threadData);

static void functionODE_system0(DATA *data, threadData_t *threadData)
{
  static void (*const eqFunctions[1])(DATA*, threadData_t*) = {
    OutputStateStamp_eqFunction_14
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

int OutputStateStamp_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  OutputStateStamp_functionLocalKnownVars(data, threadData);
  functionODE_system0(data, threadData);

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void OutputStateStamp_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {14};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "OutputStateStamp_12jac.h"
#include "OutputStateStamp_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks OutputStateStamp_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  OutputStateStamp_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  OutputStateStamp_initialLinearSystem,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  OutputStateStamp_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  OutputStateStamp_initializeDAEmodeData,
  OutputStateStamp_ODE_DAG,
  OutputStateStamp_functionODE,
  OutputStateStamp_functionAlgebraics,
  OutputStateStamp_functionDAE,
  OutputStateStamp_functionLocalKnownVars,
  OutputStateStamp_input_function,
  OutputStateStamp_input_function_init,
  OutputStateStamp_input_function_updateStartValues,
  OutputStateStamp_data_function,
  OutputStateStamp_output_function,
  OutputStateStamp_setc_function,
  OutputStateStamp_setb_function,
  OutputStateStamp_function_storeDelayed,
  OutputStateStamp_function_storeSpatialDistribution,
  OutputStateStamp_function_initSpatialDistribution,
  OutputStateStamp_updateBoundVariableAttributes,
  OutputStateStamp_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  OutputStateStamp_functionRemovedInitialEquations,
  OutputStateStamp_updateBoundParameters,
  OutputStateStamp_checkForAsserts,
  OutputStateStamp_function_ZeroCrossingsEquations,
  OutputStateStamp_function_ZeroCrossings,
  OutputStateStamp_function_updateRelations,
  OutputStateStamp_zeroCrossingDescription,
  OutputStateStamp_relationDescription,
  OutputStateStamp_function_initSample,
  OutputStateStamp_INDEX_JAC_A,
  OutputStateStamp_INDEX_JAC_ADJ,
  OutputStateStamp_INDEX_JAC_B,
  OutputStateStamp_INDEX_JAC_C,
  OutputStateStamp_INDEX_JAC_D,
  OutputStateStamp_INDEX_JAC_F,
  OutputStateStamp_INDEX_JAC_H,
  OutputStateStamp_initialAnalyticJacobianA,
  OutputStateStamp_initialAnalyticJacobianADJ,
  OutputStateStamp_initialAnalyticJacobianB,
  OutputStateStamp_initialAnalyticJacobianC,
  OutputStateStamp_initialAnalyticJacobianD,
  OutputStateStamp_initialAnalyticJacobianF,
  OutputStateStamp_initialAnalyticJacobianH,
  OutputStateStamp_functionJacA_column,
  OutputStateStamp_functionJacADJ_column,
  OutputStateStamp_functionJacB_column,
  OutputStateStamp_functionJacC_column,
  OutputStateStamp_functionJacD_column,
  OutputStateStamp_functionJacF_column,
  OutputStateStamp_functionJacH_column,
  OutputStateStamp_JacA_DAG,
  OutputStateStamp_linear_model_frame,
  OutputStateStamp_linear_model_datarecovery_frame,
  OutputStateStamp_mayer,
  OutputStateStamp_lagrange,
  OutputStateStamp_getInputVarIndicesInOptimization,
  OutputStateStamp_pickUpBoundsForInputsInOptimization,
  OutputStateStamp_setInputData,
  OutputStateStamp_getTimeGrid,
  OutputStateStamp_symbolicInlineSystem,
  OutputStateStamp_function_initSynchronous,
  OutputStateStamp_function_updateSynchronous,
  OutputStateStamp_function_equationsSynchronous,
  OutputStateStamp_inputNames,
  OutputStateStamp_dataReconciliationInputNames,
  OutputStateStamp_dataReconciliationUnmeasuredVariables,
  OutputStateStamp_read_simulation_info,
  OutputStateStamp_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "OutputStateStamp"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/OutputStateStamp-cs-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,16,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,118,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void OutputStateStamp_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &OutputStateStamp_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "OutputStateStamp";
  data->modelData->modelFilePrefix = "OutputStateStamp";
  data->modelData->modelFileName = "OutputStateStamp.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/state-reduction/OutputStateStamp-cs-default";
  data->modelData->modelGUID = "{7149b982-1e0e-4bce-99e5-34c4958da8de}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/OutputStateStamp_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 1;
  data->modelData->nDiscreteReal = 1;
  data->modelData->nVariablesRealArray = 8;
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
  data->modelData->modelDataXml.nEquations = 22;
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

