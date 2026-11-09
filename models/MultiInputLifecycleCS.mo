within ;
model MultiInputLifecycleCS
  "Two held real inputs and fixed parameters for lifecycle regression"
  parameter Real x0 = 0.5;
  parameter Real rate = 2;
  parameter Real gain = 0.25;
  input Real u(start=1);
  input Real v(start=0.125);
  output Real x(start=x0, fixed=true);
  output Real y;
equation
  der(x) = -rate*x + u + 2*v;
  y = x + gain*(u-v);
  annotation(experiment(StartTime=0, StopTime=7, Tolerance=1e-12));
end MultiInputLifecycleCS;
