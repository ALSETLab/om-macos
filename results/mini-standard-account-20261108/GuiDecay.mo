model GuiDecay "Native Mac GUI validation - Standard-account r2 check 20261108 UID502"
  parameter Real k = 1 "Decay rate";
  Real x(start=1, fixed=true) "State to plot";
equation
  der(x) = -k*x;
  annotation(
    experiment(StartTime=0, StopTime=1, Interval=0.01, Tolerance=1e-8),
    Documentation(info="<html><h1>Native Mac GUI validation</h1><p>This test checks OMEdit editing, documentation rendering, simulation, and plotting.</p><p>For k = 1, the analytic solution is x(t) = exp(-t), giving x(1) = 0.3678794412.</p></html>"),
    Diagram(graphics={Rectangle(extent={{-80,40},{80,-40}}, lineColor={0,80,160}, fillColor={230,240,255}, fillPattern=FillPattern.Solid), Text(extent={{-70,20},{70,-20}}, textString="der(x) = -k*x", textColor={0,60,120})}));
end GuiDecay;
