within ;
model ResetOutputStamp
  discrete output Real y(start=-1, fixed=true);
  output Real x(start=0.5, fixed=true);
equation
  der(x) = 1;
  when sample(0.5, 1) then
    reinit(x, -0.75);
    y = time;
  end when;
end ResetOutputStamp;
