from fractions import Fraction as Fr
import random, sys
def det(M):
    M=[r[:] for r in M]; n=len(M); d=Fr(1)
    for c in range(n):
        p=next((i for i in range(c,n) if M[i][c]!=0),None)
        if p is None: return Fr(0)
        if p!=c: M[c],M[p]=M[p],M[c]; d=-d
        d*=M[c][c]
        for i in range(c+1,n):
            fct=M[i][c]/M[c][c]
            for j in range(c,n): M[i][j]-=fct*M[c][j]
    return d
def step(p,n):
    # row n from row n-1 (p has len n)
    return [((k+1)*p[k] if k<len(p) else 0)+((n-k+1)*p[k-1] if k>0 else 0) for k in range(n+1)]
def polyroots(lams):
    a=[Fr(1)]
    for l in lams:
        a=[ (a[i] if i<len(a) else 0)*l + (a[i-1] if i>0 else 0) for i in range(len(a)+1)]
    return a  # coefficients of prod (t+l), ascending
random.seed(int(sys.argv[2]))
k=int(sys.argv[1]); bad=0; tot=0
for trial in range(int(sys.argv[3])):
    d=random.randint(k,14)
    lams=[Fr(random.choice([random.randint(1,10)/random.randint(1,10), random.randint(1,100), Fr(1,random.randint(1,100))])).limit_denominator(1000) for _ in range(d)]
    a=polyroots(lams)
    rows=[a]
    for i in range(1,k+1): rows.append(step(rows[-1],d+i))
    for c in range(0,d+1):
        M=[[ (rows[i][c+j] if c+j<len(rows[i]) else 0) for j in range(k+1)] for i in range(k+1)]
        D=det(M); tot+=1
        if D<0:
            bad+=1
            if bad<6: print("NEG d",d,"c",c,[float(x) for x in lams],float(D))
print("bad",bad,"of",tot)
