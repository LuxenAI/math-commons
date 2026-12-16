import sys
sys.path.insert(0,'scratch')
from coef import coef
import time
t=time.time();neg=[];cnt=0
NMAX=int(sys.argv[1])
for n in range(0,NMAX+1):
    for c in range(0,n+1):
        for al in range(n+1):
            for be in range(n+1-al):
                ga_lo=0
                for ga in range(n+1-al-be):
                    de=n-al-be-ga
                    tot=3*de+2*ga+be
                    if tot<3*c-12 or tot>3*c+6: continue
                    for w in ('D','S0'):
                        v=coef(w,n,c,al,be,ga); cnt+=1
                        if v<0: neg.append((w,n,c,al,be,ga,v))
print("checked",cnt,"neg",len(neg),neg[:10],time.time()-t)
