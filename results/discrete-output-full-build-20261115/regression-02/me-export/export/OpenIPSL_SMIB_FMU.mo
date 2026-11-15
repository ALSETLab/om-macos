within ;
model OpenIPSL_SMIB_FMU "SMIB with AVR/PSS and explicit FMI output signals"
  extends OpenIPSL.Examples.KundurSMIB.SMIB_AVR_PSS;
  output Real voltage(unit="1") = B1.v "Generator bus voltage";
  output Real rotorAngle(unit="rad") = G1.machine.delta "Generator rotor angle";
  output Real speed(unit="1") = G1.machine.w "Generator rotor speed (per unit)";
  annotation (
    uses(OpenIPSL(version="3.2.0-dev"), Modelica(version="4.0.0")),
    experiment(StartTime=0, StopTime=10, Interval=0.001, Tolerance=1e-8),
    Documentation(info="<html><p>Unmodified OpenIPSL SMIB_AVR_PSS physics with three explicit output aliases for FMI interoperability checks. The example contains fault application and clearing events.</p></html>"));
end OpenIPSL_SMIB_FMU;
