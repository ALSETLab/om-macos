within ;
model PhysicalClockCS
  "Physical time dependent scalar equation with a scheduled reset"
  parameter Real origin = 0;
  input Real u(start=1);
  output Real x(start=0.5, fixed=true);
  output Real y;
  output Real physicalTime;
  discrete output Integer eventCount(start=0, fixed=true);
  discrete Real eventStamp(start=-1, fixed=true);
  discrete Real eventInput(start=0, fixed=true);
equation
  der(x) = -2*x + u + (time-origin);
  y = x + 0.25*u;
  physicalTime = time;
  when sample(origin+0.0625, 1) then
    reinit(x, -0.75);
    eventCount = pre(eventCount)+1;
    eventStamp = time;
    eventInput = u;
  end when;
  annotation(experiment(StartTime=0, StopTime=2048, Tolerance=1e-12));
end PhysicalClockCS;
