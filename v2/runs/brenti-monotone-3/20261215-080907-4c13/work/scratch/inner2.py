import sys, itertools
sys.path.insert(0,'scratch')
from inner import K
for sym in (False,True):
  for which in ('D','S0'):
    neg=0;cnt=0;ex=None
    for n in range(0,10):
        for c in range(0,n+1):
            for de in range(n+1):
                for ga in range(n+1-de):
                    for be in range(n+1-de-ga):
                        if not (3*c-12<=3*de+2*ga+be<=3*c+6): continue
                        seen=set()
                        for g0 in range(ga+1):
                            for g1 in range(ga+1-g0):
                                g2=ga-g0-g1
                                s=(de+ga-g0,de+ga-g1,de+ga-g2)
                                if sym: s=tuple(sorted(s))
                                if s in seen: continue
                                seen.add(s)
                                v=K(which,n,c,s,be,sym);cnt+=1
                                if v<0:
                                    neg+=1
                                    if ex is None: ex=(n,c,de,ga,be,s,v)
    print("sym",sym,which,"cnt",cnt,"neg",neg,ex)
