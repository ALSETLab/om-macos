within ;
model InputDiscontinuityCS
  "Analytically checkable held-input and initialization experiment"
  parameter Real x0 = 1;
  parameter Real directGain = 0.25;
  input Real u(start=0.5);
  output Real x(start=x0, fixed=true);
  output Real y;
equation
  der(x) = -x + u;
  y = x + directGain*u;
  annotation(experiment(StartTime=0, StopTime=2, Tolerance=1e-12));
end InputDiscontinuityCS;
