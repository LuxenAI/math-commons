import mpmath as mp, random
mp.mp.dps=60
from math import comb, factorial
def f(m,x):
    x=mp.mpf(x)
    s=mp.mpf(0)
    for j in range(0,m+1):
        if x-j>0: s+=(-1)**j*comb(m,j)*(x-j)**(m-1)
    return s/factorial(m-1)
random.seed(1)
worst={}
for order in [2,3,4]:
  w=mp.inf
  for t in range(3000):
    ms=sorted(random.sample(range(2,16),order))
    xs=sorted(random.uniform(0,16) for _ in range(order))
    M=mp.matrix([[f(m,x) for x in xs] for m in ms])
    d=mp.det(M)
    nrm=1
    for i in range(order): nrm*=mp.sqrt(sum(M[i,j]**2 for j in range(order)))
    if nrm==0: continue
    r=d/nrm
    if r<w: w=r; arg=(ms,xs)
  print(order,mp.nstr(w,5),arg)
print("restricted")
for order in [2,3,4]:
  w=mp.inf
  for t in range(3000):
    ms=sorted(random.sample(range(2,16),order))
    xs=sorted(random.uniform(0,15) for _ in range(order))
    if any(xs[j]>=ms[j] for j in range(order)): continue
    M=mp.matrix([[f(m,x) for x in xs] for m in ms])
    d=mp.det(M)
    nrm=1
    for i in range(order): nrm*=mp.sqrt(sum(M[i,j]**2 for j in range(order)))
    if nrm==0: continue
    r=d/nrm
    if r<w: w=r; arg=(ms,xs)
  print(order,mp.nstr(w,5),arg)
