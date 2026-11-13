within ;
model LocalStamp
  discrete Real y(start=-1, fixed=true);
equation
  when sample(0.5, 1) then
    y = time;
  end when;
end LocalStamp;
