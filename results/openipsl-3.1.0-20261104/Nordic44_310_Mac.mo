within ;
model Nordic44_310_Mac "Nordic44 with tested settings for the native Mac build"
  extends OpenIPSL.Examples.N44.Original.Nordic44_Original_Case;
  annotation (
    uses(OpenIPSL(version="3.1.0"), Modelica(version="4.0.0")),
    experiment(StartTime=0, StopTime=10, Interval=0.02, Tolerance=1e-6),
    __OpenModelica_commandLineOptions="--daeMode --tearingMethod=minimalTearing --numProcs=4",
    __OpenModelica_simulationFlags(
      s="ida", r="Nordic44_310_Mac_res.csv", lv="LOG_STATS",
      variableFilter="bus_7020.v|G1_bus6500.gENSAL.SPEED"),
    Documentation(info="<html><p>This model extends the original OpenIPSL Nordic44 example without changing its equations or parameters. It saves the DAE/minimal-tearing settings tested with native OpenModelica 1.27.2 on this Mac.</p><p>Simulate for 10 seconds. Plot <code>bus_7020.v</code> or <code>G1_bus6500.gENSAL.SPEED</code>. The output filter selects these signals; change Simulation Setup / Output to include others.</p></html>"));
end Nordic44_310_Mac;
