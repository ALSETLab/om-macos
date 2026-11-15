within ;
model Coupled_FMI_CS


block ImportedStageA
  ""
  extends FMI.Internal.FMU;

  import FMI.FMI2.Types.*;
  import FMI.FMI2.Interfaces.*;
  import FMI.FMI2.Functions.*;

  parameter Modelica.Units.SI.Time communicationStepSize = 0.01 annotation(Dialog(tab="FMI", group="Parameters"));
  parameter FMI2Real directGain = 0.25;
  parameter FMI2Real u_start = 0.5 annotation(Dialog(tab="Initial", group="Start Values"));
  FMI2RealInput u(start=u_start) annotation(Placement(transformation(extent={ { -120, -10 }, { -100, 10 } }), iconTransformation(extent={ { -120, -10 }, { -100, 10 } })));
  FMI2RealOutput x annotation(Placement(transformation(extent={ { 100, 23.33333333333332 }, { 120, 43.33333333333332 } }), iconTransformation(extent={ { 100, 23.33333333333332 }, { 120, 43.33333333333332 } })));
  FMI2RealOutput y annotation(Placement(transformation(extent={ { 100, -43.333333333333336 }, { 120, -23.333333333333336 } }), iconTransformation(extent={ { 100, -43.333333333333336 }, { 120, -23.333333333333336 } })));

initial algorithm

  FMI.Internal.loadFMU(
    instance=instance,
    unzipdir=Modelica.Utilities.Files.loadResource("/Users/USER/Developer/om-macos-full-build-run-20261115-01/regression-cs-03/coupled/import/Resources/FMUs/20fd27e"),
    fmiVersion=2,
    modelIdentifier="StageA",
    instanceName=getInstanceName(),
    interfaceType=1,
    instantiationToken="{283c6a4c-8515-43ab-b3ba-34332262f292}",
    visible=visible,
    loggingOn=loggingOn,
    logFMICalls=logFMICalls,
    logToFile=logToFile,
    logFile=logFile,
    copyPlatformBinary=false);

  FMI.Internal.Logging.logMessages(instance);

  startTime := time;

  FMI2SetReal(instance, valueReferences={ 9 }, nValues=1, values={ directGain });

  FMI2SetupExperiment(instance,
    toleranceDefined=tolerance > 0.0,
    tolerance=tolerance,
    startTime=startTime,
    stopTimeDefined=stopTime < Modelica.Constants.inf,
    stopTime=stopTime);

  FMI2EnterInitializationMode(instance);

  FMI2SetReal(instance, valueReferences={ 6 }, nValues=1, values={ u_start });

  FMI2ExitInitializationMode(instance);

algorithm

  when sample(startTime, communicationStepSize) then


    if time >= startTime + communicationStepSize then
      FMI2SetReal(instance, valueReferences={ 6 }, nValues=1, values={ pre(u) });
      FMI2DoStep(instance,
        currentCommunicationPoint=time - communicationStepSize,
        communicationStepSize=communicationStepSize,
        noSetFMUStatePriorToCurrentPoint=true);
    end if;

    x := FMI2GetReal(instance, valueReference=7);
    y := FMI2GetReal(instance, valueReference=8);

  end when;

annotation (
    Icon(
      coordinateSystem(preserveAspectRatio=false, extent={ { -100, -100 }, { 100, 100 } }),
      graphics={
        Rectangle(
          extent={ { -100, -100 }, { 100, 100 } },
          lineColor={0, 0, 127},
          fillColor={255, 255, 255},
          fillPattern=FillPattern.Solid
        ),
        Bitmap(
          visible=not showLabels,
          extent={ {-90, -90}, {90, 90} },
          fileName="modelica://FMI/Resources/Images/FMU_bare.svg"
        ),
        Text(extent={ { -90, -10 }, { -90, 10 } }, textColor={0,0,0}, textString="u", horizontalAlignment=TextAlignment.Left, visible=showLabels),
        Text(extent={ { 90, 23.33333333333332 }, { 90, 43.33333333333332 } }, textColor={0,0,0}, textString="x", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(extent={ { 90, -43.333333333333336 }, { 90, -23.333333333333336 } }, textColor={0,0,0}, textString="y", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(
          extent={ {0, 150 }, {0, 110 } },
          textString="%name",
          textColor={0,0,255}
        )
      }
    ),
    Diagram(coordinateSystem(preserveAspectRatio=false, extent={ { -100, -100 }, { 100, 100 } })),
    experiment(StopTime=5.0),
    uses(FMI(version="0.0.11")),
    Documentation(info="<html><p>For more information open the FMU's <a href=\"/Users/USER/Developer/om-macos-full-build-run-20261115-01/regression-cs-03/coupled/import/Resources/FMUs/20fd27e/documentation/index.html\">original documentation</a>.</p></html>")
  );

end ImportedStageA;


block ImportedStageB
  ""
  extends FMI.Internal.FMU;

  import FMI.FMI2.Types.*;
  import FMI.FMI2.Interfaces.*;
  import FMI.FMI2.Functions.*;

  parameter Modelica.Units.SI.Time communicationStepSize = 0.01 annotation(Dialog(tab="FMI", group="Parameters"));
  parameter FMI2Real u_start = 1.125 annotation(Dialog(tab="Initial", group="Start Values"));
  FMI2RealInput u(start=u_start) annotation(Placement(transformation(extent={ { -120, -10 }, { -100, 10 } }), iconTransformation(extent={ { -120, -10 }, { -100, 10 } })));
  FMI2RealOutput z annotation(Placement(transformation(extent={ { 100, -10 }, { 120, 10 } }), iconTransformation(extent={ { 100, -10 }, { 120, 10 } })));

initial algorithm

  FMI.Internal.loadFMU(
    instance=instance,
    unzipdir=Modelica.Utilities.Files.loadResource("/Users/USER/Developer/om-macos-full-build-run-20261115-01/regression-cs-03/coupled/import/Resources/FMUs/a8ca175"),
    fmiVersion=2,
    modelIdentifier="StageB",
    instanceName=getInstanceName(),
    interfaceType=1,
    instantiationToken="{1e985951-ce58-438a-9ef3-918bc1d82f6d}",
    visible=visible,
    loggingOn=loggingOn,
    logFMICalls=logFMICalls,
    logToFile=logToFile,
    logFile=logFile,
    copyPlatformBinary=false);

  FMI.Internal.Logging.logMessages(instance);

  startTime := time;


  FMI2SetupExperiment(instance,
    toleranceDefined=tolerance > 0.0,
    tolerance=tolerance,
    startTime=startTime,
    stopTimeDefined=stopTime < Modelica.Constants.inf,
    stopTime=stopTime);

  FMI2EnterInitializationMode(instance);

  FMI2SetReal(instance, valueReferences={ 3 }, nValues=1, values={ u_start });

  FMI2ExitInitializationMode(instance);

algorithm

  when sample(startTime, communicationStepSize) then


    if time >= startTime + communicationStepSize then
      FMI2SetReal(instance, valueReferences={ 3 }, nValues=1, values={ pre(u) });
      FMI2DoStep(instance,
        currentCommunicationPoint=time - communicationStepSize,
        communicationStepSize=communicationStepSize,
        noSetFMUStatePriorToCurrentPoint=true);
    end if;

    z := FMI2GetReal(instance, valueReference=4);

  end when;

annotation (
    Icon(
      coordinateSystem(preserveAspectRatio=false, extent={ { -100, -100 }, { 100, 100 } }),
      graphics={
        Rectangle(
          extent={ { -100, -100 }, { 100, 100 } },
          lineColor={0, 0, 127},
          fillColor={255, 255, 255},
          fillPattern=FillPattern.Solid
        ),
        Bitmap(
          visible=not showLabels,
          extent={ {-90, -90}, {90, 90} },
          fileName="modelica://FMI/Resources/Images/FMU_bare.svg"
        ),
        Text(extent={ { -90, -10 }, { -90, 10 } }, textColor={0,0,0}, textString="u", horizontalAlignment=TextAlignment.Left, visible=showLabels),
        Text(extent={ { 90, -10 }, { 90, 10 } }, textColor={0,0,0}, textString="z", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(
          extent={ {0, 150 }, {0, 110 } },
          textString="%name",
          textColor={0,0,255}
        )
      }
    ),
    Diagram(coordinateSystem(preserveAspectRatio=false, extent={ { -100, -100 }, { 100, 100 } })),
    experiment(StopTime=5.0),
    uses(FMI(version="0.0.11")),
    Documentation(info="<html><p>For more information open the FMU's <a href=\"/Users/USER/Developer/om-macos-full-build-run-20261115-01/regression-cs-03/coupled/import/Resources/FMUs/a8ca175/documentation/index.html\">original documentation</a>.</p></html>")
  );

end ImportedStageB;
  parameter Real communicationStep = 0.0125;
  parameter Real directGain = 0.25;
  ImportedStageA a(communicationStepSize=communicationStep, directGain=directGain,
    u_start=0.5, tolerance=1e-12, stopTime=5.00625);
  ImportedStageB b(communicationStepSize=communicationStep,
    u_start=1+0.5*directGain, tolerance=1e-12, stopTime=5.00625);
  output Real x = a.x;
  output Real z = b.z;
  output Real y = a.y;
equation
  a.u = b.z;
  b.u = a.y;
  annotation(experiment(StartTime=0,StopTime=5.00625,Interval=0.0125,Tolerance=1e-10),
    __OpenModelica_commandLineOptions="--numProcs=4",
    __OpenModelica_simulationFlags(s="dassl", variableFilter="x|z|y"));
end Coupled_FMI_CS;
