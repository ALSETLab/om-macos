within ;
model StateInput
  input Real u(start=1);
  discrete output Real y(start=0, fixed=true);
  Real x(start=0.5, fixed=true);
equation
  der(x) = -2*x + u;
  when sample(0.5, 1) then
    y = u;
  end when;
end StateInput;
