n := 6
fact := 1
i := 1
L1:
t1 := i <= n
ifFalse t1 goto L2
t2 := fact * i
fact := t2
t3 := i + 1
i := t3
goto L1
L2:
print fact
