/* Main Simulation File */

#if defined(__cplusplus)
extern "C" {
#endif

#include "ContinuousOutput_model.h"
#include "simulation/solver/events.h"
#include "simulation/arrayIndex.h"



/* dummy VARINFO and FILEINFO */
const VAR_INFO dummyVAR_INFO = omc_dummyVarInfo;

int ContinuousOutput_input_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ContinuousOutput_input_function_init(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ContinuousOutput_input_function_updateStartValues(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ContinuousOutput_inputNames(DATA *data, char ** names){
  
  return 0;
}

int ContinuousOutput_data_function(DATA *data, threadData_t *threadData)
{
  return 0;
}

int ContinuousOutput_dataReconciliationInputNames(DATA *data, char ** names){
  
  return 0;
}

int ContinuousOutput_dataReconciliationUnmeasuredVariables(DATA *data, char ** names)
{
  
  return 0;
}

int ContinuousOutput_output_function(DATA *data, threadData_t *threadData)
{
  data->simulationInfo->outputVars[0] = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* y variable */);
  
  return 0;
}

int ContinuousOutput_setc_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}

int ContinuousOutput_setb_function(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


/*
equation index: 5
type: SIMPLE_ASSIGN
$y_der = 1.0
*/
void ContinuousOutput_eqFunction_5(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,5};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[2]] /* $y_der variable */) = 1.0;
  threadData->lastEquationSolved = 5;
}

/*
equation index: 6
type: SIMPLE_ASSIGN
$DER.$outputAlias_y = 1.0
*/
void ContinuousOutput_eqFunction_6(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,6};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[0]] /* der($outputAlias_y) DUMMY_DER */) = 1.0;
  threadData->lastEquationSolved = 6;
}

/*
equation index: 7
type: SIMPLE_ASSIGN
y = time
*/
void ContinuousOutput_eqFunction_7(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,7};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* y variable */) = data->localData[0]->timeValue;
  threadData->lastEquationSolved = 7;
}

/*
equation index: 8
type: SIMPLE_ASSIGN
$outputAlias_y = y
*/
void ContinuousOutput_eqFunction_8(DATA *data, threadData_t *threadData)
{
  const int equationIndexes[2] = {1,8};
  (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[1]] /* $outputAlias_y DUMMY_STATE */) = (data->localData[0]->realVars[data->simulationInfo->realVarsIndex[3]] /* y variable */);
  threadData->lastEquationSolved = 8;
}

OMC_DISABLE_OPT
int ContinuousOutput_functionDAE(DATA *data, threadData_t *threadData)
{
  int equationIndexes[1] = {0};
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_DAE);
#endif

  data->simulationInfo->needToIterate = 0;
  data->simulationInfo->discreteCall = 1;
  ContinuousOutput_functionLocalKnownVars(data, threadData);
  static void (*const eqFunctions[4])(DATA*, threadData_t*) = {
    ContinuousOutput_eqFunction_5,
    ContinuousOutput_eqFunction_6,
    ContinuousOutput_eqFunction_7,
    ContinuousOutput_eqFunction_8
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


int ContinuousOutput_functionLocalKnownVars(DATA *data, threadData_t *threadData)
{
  
  return 0;
}


int ContinuousOutput_functionODE(DATA *data, threadData_t *threadData)
{
#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_tick(SIM_TIMER_FUNCTION_ODE);
#endif

  
  data->simulationInfo->callStatistics.functionODE++;
  
  ContinuousOutput_functionLocalKnownVars(data, threadData);
  /* no ODE systems */

#if !defined(OMC_MINIMAL_RUNTIME)
  if (measure_time_flag) rt_accumulate(SIM_TIMER_FUNCTION_ODE);
#endif

  return 0;
}

void ContinuousOutput_ODE_DAG(DATA* data, threadData_t* threadData)
{
  const size_t eqMap[] = {};
  buildEvalDAG_ODE(data->modelData, sizeof(eqMap)/sizeof(size_t), eqMap);
}

/* forward the main in the simulation runtime */
extern int _main_SimulationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);
extern int _main_OptimizationRuntime(int argc, char **argv, DATA *data, threadData_t *threadData);

#include "ContinuousOutput_12jac.h"
#include "ContinuousOutput_13opt.h"

struct OpenModelicaGeneratedFunctionCallbacks ContinuousOutput_callback = {
  NULL,    /* performSimulation */
  NULL,    /* performQSSSimulation */
  NULL,    /* updateContinuousSystem */
  ContinuousOutput_callExternalObjectDestructors,    /* callExternalObjectDestructors */
  NULL,    /* initialNonLinearSystem */
  NULL,    /* initialLinearSystem */
  NULL,    /* initialMixedSystem */
  #if !defined(OMC_NO_STATESELECTION)
  ContinuousOutput_initializeStateSets,
  #else
  NULL,
  #endif    /* initializeStateSets */
  ContinuousOutput_initializeDAEmodeData,
  ContinuousOutput_ODE_DAG,
  ContinuousOutput_functionODE,
  ContinuousOutput_functionAlgebraics,
  ContinuousOutput_functionDAE,
  ContinuousOutput_functionLocalKnownVars,
  ContinuousOutput_input_function,
  ContinuousOutput_input_function_init,
  ContinuousOutput_input_function_updateStartValues,
  ContinuousOutput_data_function,
  ContinuousOutput_output_function,
  ContinuousOutput_setc_function,
  ContinuousOutput_setb_function,
  ContinuousOutput_function_storeDelayed,
  ContinuousOutput_function_storeSpatialDistribution,
  ContinuousOutput_function_initSpatialDistribution,
  ContinuousOutput_updateBoundVariableAttributes,
  ContinuousOutput_functionInitialEquations,
  GLOBAL_EQUIDISTANT_HOMOTOPY,
  NULL,
  ContinuousOutput_functionRemovedInitialEquations,
  ContinuousOutput_updateBoundParameters,
  ContinuousOutput_checkForAsserts,
  ContinuousOutput_function_ZeroCrossingsEquations,
  ContinuousOutput_function_ZeroCrossings,
  ContinuousOutput_function_updateRelations,
  ContinuousOutput_zeroCrossingDescription,
  ContinuousOutput_relationDescription,
  ContinuousOutput_function_initSample,
  ContinuousOutput_INDEX_JAC_A,
  ContinuousOutput_INDEX_JAC_ADJ,
  ContinuousOutput_INDEX_JAC_B,
  ContinuousOutput_INDEX_JAC_C,
  ContinuousOutput_INDEX_JAC_D,
  ContinuousOutput_INDEX_JAC_F,
  ContinuousOutput_INDEX_JAC_H,
  ContinuousOutput_initialAnalyticJacobianA,
  ContinuousOutput_initialAnalyticJacobianADJ,
  ContinuousOutput_initialAnalyticJacobianB,
  ContinuousOutput_initialAnalyticJacobianC,
  ContinuousOutput_initialAnalyticJacobianD,
  ContinuousOutput_initialAnalyticJacobianF,
  ContinuousOutput_initialAnalyticJacobianH,
  ContinuousOutput_functionJacA_column,
  ContinuousOutput_functionJacADJ_column,
  ContinuousOutput_functionJacB_column,
  ContinuousOutput_functionJacC_column,
  ContinuousOutput_functionJacD_column,
  ContinuousOutput_functionJacF_column,
  ContinuousOutput_functionJacH_column,
  ContinuousOutput_JacA_DAG,
  ContinuousOutput_linear_model_frame,
  ContinuousOutput_linear_model_datarecovery_frame,
  ContinuousOutput_mayer,
  ContinuousOutput_lagrange,
  ContinuousOutput_getInputVarIndicesInOptimization,
  ContinuousOutput_pickUpBoundsForInputsInOptimization,
  ContinuousOutput_setInputData,
  ContinuousOutput_getTimeGrid,
  ContinuousOutput_symbolicInlineSystem,
  ContinuousOutput_function_initSynchronous,
  ContinuousOutput_function_updateSynchronous,
  ContinuousOutput_function_equationsSynchronous,
  ContinuousOutput_inputNames,
  ContinuousOutput_dataReconciliationInputNames,
  ContinuousOutput_dataReconciliationUnmeasuredVariables,
  ContinuousOutput_read_simulation_info,
  ContinuousOutput_read_input_fmu,
  NULL,
  NULL,
  -1,
  NULL,
  NULL,
  -1

};

#define _OMC_LIT_RESOURCE_0_name_data "ContinuousOutput"
#define _OMC_LIT_RESOURCE_0_dir_data "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/matrix/ContinuousOutput-cs-default"
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_name,16,_OMC_LIT_RESOURCE_0_name_data);
static const MMC_DEFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir,109,_OMC_LIT_RESOURCE_0_dir_data);

static const MMC_DEFSTRUCTLIT(_OMC_LIT_RESOURCES,2,MMC_ARRAY_TAG) {MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_name), MMC_REFSTRINGLIT(_OMC_LIT_RESOURCE_0_dir)}};
void ContinuousOutput_setupDataStruc(DATA *data, threadData_t *threadData)
{
  assertStreamPrint(threadData,0!=data, "Error while initialize Data");
  threadData->localRoots[LOCAL_ROOT_SIMULATION_DATA] = data;
  data->callback = &ContinuousOutput_callback;
  OpenModelica_updateUriMapping(threadData, MMC_REFSTRUCTLIT(_OMC_LIT_RESOURCES));
  data->modelData->modelName = "ContinuousOutput";
  data->modelData->modelFilePrefix = "ContinuousOutput";
  data->modelData->modelFileName = "ContinuousOutput.mo";
  data->modelData->resultFileName = NULL;
  data->modelData->modelDir = "/Users/USER/Developer/om-macos-discrete-output-build-20261112-01/matrix/ContinuousOutput-cs-default";
  data->modelData->modelGUID = "{3b1a9b37-8d8d-4168-b732-f2e00082872b}";
  data->modelData->initXMLData = NULL;
  data->modelData->modelDataXml.infoXMLData = NULL;
  GC_asprintf(&data->modelData->modelDataXml.fileName, "%s/ContinuousOutput_info.json", data->modelData->resourcesDir);
  data->modelData->runTestsuite = 0;
  data->modelData->nStatesArray = 0;
  data->modelData->nDiscreteReal = 0;
  data->modelData->nVariablesRealArray = 4;
  data->modelData->nVariablesIntegerArray = 0;
  data->modelData->nVariablesBooleanArray = 0;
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
  data->modelData->nSamples = 0;
  data->modelData->nRelations = 0;
  data->modelData->nMathEvents = 0;
  data->modelData->nExtObjs = 0;
  data->modelData->modelDataXml.modelInfoXmlLength = 0;
  data->modelData->modelDataXml.nFunctions = 0;
  data->modelData->modelDataXml.nProfileBlocks = 0;
  data->modelData->modelDataXml.nEquations = 9;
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

