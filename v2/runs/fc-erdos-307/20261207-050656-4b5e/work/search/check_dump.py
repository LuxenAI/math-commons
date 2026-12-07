import sys
from fractions import Fraction as F
Y=307
ps=[p for p in range(2,Y+1) if all(p%d for d in range(2,int(p**.5)+1))]
seen=set(); bad=0
for line in open("dump307.txt"):
    e,f=line.split(); E=int(e,16); f=int(f,16)
    seen.add(E)
    U=[p for j,p in enumerate(ps) if not (E>>j)&1]
    T=1
    for p in U: T*=p
    fail=0
    for j,p in enumerate(ps):
        if p>2 and not (E>>j)&1:
            if pow((T//p)%p,(p-1)//2,p)!=1: fail|=1<<j
    if fail!=f: bad+=1
# independent enumeration of all E with exact sum_U > 2
seen.add(0)
S=sum(F(1,p) for p in ps)
cnt=0
def rec(i,s,E):
    global cnt
    if S-s>2:
        cnt+=1
        assert E in seen, E
    for j in range(i,len(ps)):
        if S-s-F(1,ps[j])>2: rec(j+1,s+F(1,ps[j]),E|(1<<j))
rec(0,F(0),0)
print("lines",len(seen),"mismatch",bad,"exact sets",cnt)
