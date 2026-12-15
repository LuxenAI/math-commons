import sys, itertools
sys.path.insert(0,'scratch')
from coef import Lval, multinom
def K(which,n,c,s,beta,sym):
    tot=0
    for a in itertools.product(range(c-4,c+3),repeat=3):
        if min(a)<0: continue
        b=[a[j]-s[j] for j in range(3)]
        if min(b)<0 or sum(b)!=beta: continue
        N=multinom(beta,b)
        perms=list(itertools.permutations(range(3))) if sym else [(0,1,2)]
        L=0
        for p in perms:
            ap=tuple(a[p[j]] for j in range(3))
            if which=='D': L+=Lval(n,c,1,ap)-Lval(n,c,0,ap)
            else: L+=Lval(n,c,0,ap)
        tot+=N*L
    return tot
if __name__=="__main__":
  for sym in (False,True):
   for which in ('D','S0'):
     neg=0;cnt=0;ex=None
     for n in range(0,10):
         for c in range(0,n+1):
             for s in itertools.product(range(0,n+1),repeat=3):
                 for beta in range(0,n+1-max(s)+0):
                     # require feasibility: s_j<=... total degree constraint loosely
                     if not (3*c-12<=sum(s)+beta<=3*c+6): continue
                     v=K(which,n,c,s,beta,sym); cnt+=1
                     if v<0:
                         neg+=1
                         if ex is None: ex=(n,c,s,beta,v)
     print("sym",sym,which,"cnt",cnt,"neg",neg,ex)
 