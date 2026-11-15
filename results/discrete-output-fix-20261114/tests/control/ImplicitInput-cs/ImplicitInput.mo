within ;
model ImplicitInput
  input Real u(start=1);
  output Real y(start=0, fixed=true);
equation
  when sample(0.5, 1) then
    y = u;
  end when;
end ImplicitInput;
