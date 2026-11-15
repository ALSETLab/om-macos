within ;
model TestSMIBCSOnly
  extends ImportedSMIBCSOnly(communicationStepSize=0.001,tolerance=1e-8);
  annotation(experiment(StartTime=0,StopTime=10,Interval=0.001,Tolerance=1e-8));
end TestSMIBCSOnly;
