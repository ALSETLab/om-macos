within ;
model ParameterCapture
  parameter Real u=1;
  discrete output Real y(start=0, fixed=true);
equation
  when sample(0.5, 1) then
    y = u;
  end when;
end ParameterCapture;
