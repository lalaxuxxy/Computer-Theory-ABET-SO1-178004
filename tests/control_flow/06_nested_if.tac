score := 85
grade := 0
t1 := score >= 90
ifFalse t1 goto L1
grade := 4
goto L2
L1:
t2 := score >= 80
ifFalse t2 goto L3
bonus := 1
t3 := 3 + bonus
grade := t3
goto L4
L3:
grade := 2
L4:
L2:
print grade
