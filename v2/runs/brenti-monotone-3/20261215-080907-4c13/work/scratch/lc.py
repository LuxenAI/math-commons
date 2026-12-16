import random, sympy as sp, math
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
Df=sp.lambdify((n,c)+X,D)
random.seed(5)
bad=0;worst=0
for trial in range(200000):
    # random log-concave window: a_{i+1}/a_i decreasing ratios
    r=sorted([math.exp(random.uniform(-8,8)) for _ in range(5)],reverse=True)
    a=[1.0]
    for q in r: a.append(a[-1]*q)
    z=random.randint(0,3)
    a=[0.0]*z+a[:6-z] if random.random()<0.3 else a
    win=[0.0]+a
    cc=random.randint(0,40); nn=cc+random.randint(0,40)
    v=Df(nn,cc,*win)
    scale=max(win)**3
    if v< -1e-9*scale*(nn+1)**6:
        bad+=1
        if bad<4: print(nn,cc,win,v)
print("bad",bad)
