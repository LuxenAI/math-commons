import random, itertools
from sympy import Matrix
random.seed(1)
n=8; r=4
A=Matrix(n,n,lambda i,j:random.randint(-9,9))
def m(R,C): R=sorted(R);C=sorted(C); return A.extract(R,C).det()
beta=[1,2,3,4]
for drop in ['first','last']:
  bp = beta[1:] if drop=='first' else beta[:-1]
  ok=True
  for i,j,l in itertools.combinations(range(n),3):
    rest=[x for x in range(n) if x not in (i,j,l)]
    for om in itertools.combinations(rest,r-2):
      om=list(om)
      L=m(om+[i,l],beta)*m(om+[j],bp)
      R=m(om+[i,j],beta)*m(om+[l],bp)+m(om+[j,l],beta)*m(om+[i],bp)
      if L!=R: ok=False
  print(drop,ok)
