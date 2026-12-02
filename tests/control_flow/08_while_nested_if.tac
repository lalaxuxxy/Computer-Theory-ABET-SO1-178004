n := 1
evenSum := 0
oddSum := 0
L1:
t1 := n <= 6
ifFalse t1 goto L2
t2 := n / 2
half := t2
t3 := half * 2
t4 := t3 == n
ifFalse t4 goto L3
t5 := evenSum + n
evenSum := t5
goto L4
L3:
t6 := oddSum + n
oddSum := t6
L4:
t7 := n + 1
n := t7
goto L1
L2:
print evenSum
print oddSum
