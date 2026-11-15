within ;
model OpenIPSL_SMIB_CS_FMU "SMIB with physical states retained for FMI 2 CS export"
  extends OpenIPSL.Examples.KundurSMIB.SMIB_AVR_PSS(
    G1(machine(
      delta(stateSelect=StateSelect.always),
      e2d(stateSelect=StateSelect.always),
      e2q(stateSelect=StateSelect.always))));
  output Real voltage(unit="1") = B1.v "Generator bus voltage";
  output Real rotorAngle(unit="rad") = G1.machine.delta "Generator rotor angle";
  output Real speed(unit="1") = G1.machine.w "Generator rotor speed (per unit)";
  annotation (
    uses(OpenIPSL(version="3.2.0-dev"), Modelica(version="4.0.0")),
    experiment(StartTime=0, StopTime=10, Interval=0.001, Tolerance=1e-8),
    Documentation(info="<html><p>This wrapper retains the original SMIB_AVR_PSS equations and parameters. Three state-selection attributes keep the generator rotor angle and subtransient voltages as states when exporting FMI 2 Co-Simulation. This is a model-specific workaround for the tested OpenModelica 1.27.2 export path.</p></html>"));
end OpenIPSL_SMIB_CS_FMU;
