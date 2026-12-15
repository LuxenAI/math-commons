from fractions import Fraction as Fr
from math import comb, factorial
import random, itertools
def f(m,x):
    # density of sum of m uniforms at x (exact rational)
    if x<=0 or x>=m: return Fr(0)
    s=Fr(0); j=0
    while j<x:
        s+=(-1)**j*comb(m,j)*(x-j)**(m-1); j+=1
    return s/factorial(m-1)
def det(M):
    M=[r[:] for r in M]; n=len(M); d=Fr(1)
    for c in range(n):
        p=next((i for i in range(c,n) if M[i][c]!=0),None)
        if p is None: return 0
        if p!=c: M[c],M[p]=M[p],M[c]; d=-d
        d*=M[c][c]
        for i in range(c+1,n):
            fct=M[i][c]/M[c][c]
            for j in range(c,n): M[i][j]-=fct*M[c][j]
    return d
random.seed(1)
bad=0
for p in [2,3]:
  for trial in range(20000):
    ms=sorted(random.sample(range(1,12),p))
    xs=sorted(Fr(random.randint(1,120),10) for _ in range(p))
    if len(set(xs))<p: continue
    d=det([[f(m,x) for x in xs] for m in ms])
    if d<0:
        bad+=1
        if bad<10: print(p,ms,[str(x) for x in xs],float(d))
print("bad",bad)
