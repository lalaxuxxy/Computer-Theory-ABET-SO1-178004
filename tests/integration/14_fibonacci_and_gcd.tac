count := 7
a := 0
b := 1
k := 1
L1:
t1 := k < count
ifFalse t1 goto L2
t2 := a + b
next := t2
a := b
b := next
t3 := k + 1
k := t3
goto L1
L2:
print b
x := 48
y := 18
L3:
t4 := x != y
ifFalse t4 goto L4
t5 := x > y
ifFalse t5 goto L5
t6 := x - y
x := t6
goto L6
L5:
t7 := y - x
y := t7
L6:
goto L3
L4:
print x
