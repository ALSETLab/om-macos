within ;
model CoupledFMU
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
    __OpenModelica_simulationFlags(s="dassl", variableFilter="x|z|y"));
end CoupledFMU;
