within ;
model IntegerCounter
  output Integer y(start=0, fixed=true);
equation
  when sample(0.5, 1) then
    y = pre(y) + 1;
  end when;
end IntegerCounter;
