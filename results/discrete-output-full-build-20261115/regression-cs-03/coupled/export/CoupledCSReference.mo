within ;
package CoupledCSReference
  "Two linear subsystems for independently checkable FMI 2 coupling"
  model StageA
    parameter Real directGain = 0.25;
    input Real u(start=0.5);
    output Real x(start=1, fixed=true);
    output Real y;
  equation
    der(x) = -x + u;
    y = x + directGain*u;
    annotation(experiment(StartTime=0, StopTime=5, Tolerance=1e-12));
  end StageA;

  model StageB
    input Real u(start=1.125);
    output Real z(start=0.5, fixed=true);
  equation
    der(z) = -2*z + u;
    annotation(experiment(StartTime=0, StopTime=5, Tolerance=1e-12));
  end StageB;

  model Monolithic
    parameter Real directGain = 0.25;
    StageA a(directGain=directGain);
    StageB b;
    output Real x = a.x;
    output Real z = b.z;
    output Real y = a.y;
  equation
    a.u = b.z;
    b.u = a.y;
    annotation(experiment(StartTime=0, StopTime=5, Interval=0.0125,
      Tolerance=1e-10));
  end Monolithic;
end CoupledCSReference;
