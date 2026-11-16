within ;

block ImportedDecay
  ""
  extends FMI.Internal.FMU;

  import FMI.FMI2.Types.*;
  import FMI.FMI2.Interfaces.*;
  import FMI.FMI2.Functions.*;

  parameter Modelica.Units.SI.Time communicationStepSize = 0.01 annotation(Dialog(tab="FMI", group="Parameters"));
  FMI2RealOutput x annotation(Placement(transformation(extent={ { 100, -10 }, { 120, 10 } }), iconTransformation(extent={ { 100, -10 }, { 120, 10 } })));

initial algorithm

  FMI.Internal.loadFMU(
    instance=instance,
    unzipdir=Modelica.Utilities.Files.loadResource("modelica://ImportedDecay/Resources/FMUs/d83e333"),
    fmiVersion=2,
    modelIdentifier="DecayCS",
    instanceName=getInstanceName(),
    interfaceType=1,
    instantiationToken="{a53fa6c2-2da8-443f-a5cf-2baf826d2363}",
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

  FMI2ExitInitializationMode(instance);

algorithm

  when sample(startTime, communicationStepSize) then

    if time >= startTime + communicationStepSize then
      FMI2DoStep(instance,
        currentCommunicationPoint=time - communicationStepSize,
        communicationStepSize=communicationStepSize,
        noSetFMUStatePriorToCurrentPoint=true);
    end if;

    x := FMI2GetReal(instance, valueReference=2);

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
        Text(extent={ { 90, -10 }, { 90, 10 } }, textColor={0,0,0}, textString="x", horizontalAlignment=TextAlignment.Right, visible=showLabels),
        Text(
          extent={ {0, 150 }, {0, 110 } },
          textString="%name",
          textColor={0,0,255}
        )
      }
    ),
    Diagram(coordinateSystem(preserveAspectRatio=false, extent={ { -100, -100 }, { 100, 100 } })),
    experiment(StopTime=1.0),
    uses(FMI(version="0.0.11")),
    Documentation(info="<html><p>For more information open the FMU's <a href=\"modelica://ImportedDecay/Resources/FMUs/d83e333/documentation/index.html\">original documentation</a>.</p></html>")
  );

end ImportedDecay;