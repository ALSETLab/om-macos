within ;
model DiscreteConstant
  discrete output Real y(start=-1, fixed=true);
equation
  when sample(0.5, 1) then
    y = 2;
  end when;
end DiscreteConstant;
