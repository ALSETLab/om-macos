within ;
model TestDecay
 extends ImportedDecay(communicationStepSize=0.001,tolerance=1e-8);
 annotation(experiment(StartTime=0,StopTime=1,Interval=0.001,Tolerance=1e-8));
end TestDecay;
