within ;
model DiscreteInput
  input Real u(start=1);
  discrete output Real y(start=0, fixed=true);
equation
  when sample(0.5, 1) then
    y = u;
  end when;
end DiscreteInput;
