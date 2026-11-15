within ;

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
    unzipdir=Modelica.Utilities.Files.loadResource("modelica://ImportedStageB/Resources/FMUs/a8ca175"),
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
    Documentation(info="<html><p>For more information open the FMU's <a href=\"modelica://ImportedStageB/Resources/FMUs/a8ca175/documentation/index.html\">original documentation</a>.</p></html>")
  );

end ImportedStageB;