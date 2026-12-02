t := true
f := false
t1 := false
ifFalse t goto L1
t2 := !f
t1 := t2
L1:
r1 := t1
t3 := true
if f goto L2
t4 := false
ifFalse t goto L3
t4 := false
L3:
t3 := t4
L2:
r2 := t3
t5 := true
t6 := !f
if t6 goto L4
t5 := f
L4:
r3 := t5
print r1
print r2
print r3
