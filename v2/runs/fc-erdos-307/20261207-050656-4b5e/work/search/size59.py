# Exact enumeration of all 59-element sets U of primes with sum_{p in U} 1/p > 2,
# and for each a witness odd prime w in U with (T(U)/w | w) = -1  (T = prod U).
# Writes cert/size59_witnesses.txt.
from fractions import Fraction as F
import math
ps=[p for p in range(2,2000) if all(p%d for d in range(2,math.isqrt(p)+1))]
K=59
out=[]; nsq=0
def check(U):
    global nsq
    T=math.prod(U)
    for w in U:
        if w>2 and pow((T//w)%w,(w-1)//2,w)!=1:
            return w
    # no Legendre witness: test squares directly
    sig=sum(T//p for p in U); nsq+=1
    a,b=sig+2*T,sig-2*T
    raise SystemExit("NO WITNESS for %r; squares: %s %s"%(U,math.isqrt(a)**2==a,b>=0 and math.isqrt(b)**2==b))
def rec(i,k,s,U):
    if k==0:
        if s>2: out.append((tuple(U),check(U)))
        return
    for j in range(i,len(ps)-k+1):
        # max achievable with k primes starting at j
        if s+sum(F(1,q) for q in ps[j:j+k])<=2: break
        U.append(ps[j]); rec(j+1,k-1,s+F(1,ps[j]),U); U.pop()
rec(0,K,F(0),[])
first=ps[:60]
with open("cert/size59_witnesses.txt","w") as f:
    for U,w in out:
        # encode U by the primes among the first 60 primes that are missing, and the extra primes (> 281) present
        miss=[p for p in first if p not in U]; extra=[p for p in U if p>281]
        f.write("missing %s ; extra %s ; witness %d\n"%(",".join(map(str,miss)),",".join(map(str,extra)) or "-",w))
print(len(out),"sets; max prime",max(max(U) for U,_ in out))
