within ;
model TinyIntervalCS
  "Constant derivative probe for representationally small integration intervals"
  parameter Real slope = 1;
  input Real u(start=1);
  output Real x(start=0.5, fixed=true);
equation
  der(x) = slope*u;
  annotation(experiment(StartTime=0, StopTime=2048, Tolerance=1e-12));
end TinyIntervalCS;
