x := 5
y := 10
z := 0
t1 := x < y
ifFalse t1 goto L1
z := 1
goto L2
L1:
z := 0
L2:
print z
