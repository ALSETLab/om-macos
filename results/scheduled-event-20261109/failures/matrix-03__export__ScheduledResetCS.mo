within ;
model ScheduledResetCS
  "One scheduled sample event resets a scalar state and records its held input"
  parameter Real eventTime = 1;
  input Real u(start=1);
  output Real x(start=0.5, fixed=true, stateSelect=StateSelect.always);
  output Real y;
  discrete output Integer eventCount(start=0, fixed=true);
  discrete output Real eventStamp(start=-1, fixed=true);
  discrete output Real eventInput(start=0, fixed=true);
equation
  der(x) = -2*x + u;
  y = x + 0.25*u;
  when sample(eventTime, 10) then
    reinit(x, -0.75);
    eventCount = pre(eventCount) + 1;
    eventStamp = time;
    eventInput = u;
  end when;
  annotation(experiment(StartTime=0, StopTime=3, Tolerance=1e-12));
end ScheduledResetCS;
