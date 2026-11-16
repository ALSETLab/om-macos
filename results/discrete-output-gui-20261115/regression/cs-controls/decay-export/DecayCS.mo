within ;
model DecayCS
 output Real x(start=1,fixed=true);
equation
 der(x)=-x;
 annotation(experiment(StartTime=0,StopTime=1,Interval=0.001,Tolerance=1e-8));
end DecayCS;
