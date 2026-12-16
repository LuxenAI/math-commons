import random, sympy as sp
from fractions import Fraction
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
Df=sp.lambdify((n,c)+X,D)
random.seed(3)
vals=[0,1,2,3,5,7,10,30,100,1000,10**5]
bad=0
for trial in range(30000):
    d=random.randint(1,14)
    roots=[Fraction(random.choice(vals),random.choice(vals[1:])) for _ in range(d)]
    f=[Fraction(1)]
    for r in roots:
        g=[Fraction(0)]*(len(f)+1)
        for i,a in enumerate(f):
            g[i]+=a*r; g[i+1]+=a
        f=g
    # pick window start s (index of x_{c-4}) possibly negative
    s=random.randint(-6,len(f))
    win=[f[s+i] if 0<=s+i<len(f) else 0 for i in range(7)]
    cc=random.randint(0,30)
    nn=cc+random.randint(0,30)
    v=Df(nn,cc,*win)
    if v<0:
        bad+=1
        if bad<6: print("neg",nn,cc,[float(w) for w in win],float(v))
print("bad",bad)
