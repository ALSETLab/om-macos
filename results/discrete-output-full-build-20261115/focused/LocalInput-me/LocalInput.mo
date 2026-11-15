within ;
model LocalInput
  input Real u(start=1);
  discrete Real y(start=0, fixed=true);
equation
  when sample(0.5, 1) then
    y = u;
  end when;
end LocalInput;
