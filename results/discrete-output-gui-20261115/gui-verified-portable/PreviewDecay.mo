within ;
model PreviewDecay "Edited and saved in the isolated GUI preview"
  Real x(start=1, fixed=true);
equation
  der(x) = -x;
  annotation(experiment(StartTime=0, StopTime=1, Interval=0.01, Tolerance=1e-8),
    Documentation(info="<html><h1>Compiler repair preview</h1><p>GUI acceptance model: exponential decay from x(0) = 1.</p><p>The reference is x(t) = exp(-t). The final value is approximately 0.3678794412.</p></html>"));
end PreviewDecay;
