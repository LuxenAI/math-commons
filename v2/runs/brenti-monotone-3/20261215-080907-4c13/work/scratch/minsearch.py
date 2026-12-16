import random, sympy as sp, math, sys
import numpy as np
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
Df=sp.lambdify((n,c)+X,D)
random.seed(7)
cc,nn=int(sys.argv[1]),int(sys.argv[2])
best=1e9;arg=None
for trial in range(100000):
    d=random.randint(1,10)
    roots=np.exp(np.random.uniform(-10,10,d))
    f=np.array([1.0])
    for r in roots: f=np.convolve(f,[r,1.0])
    f=f/ f.max()
    s=random.randint(-6,len(f))
    win=[f[s+i] if 0<=s+i<len(f) else 0 for i in range(7)]
    win[0]=0
    nr=math.sqrt(sum(w*w for w in win))
    if nr==0: continue
    v=Df(nn,cc,*win)/nr**3
    if v<best: best=v;arg=(win,roots)
print(best,arg)
