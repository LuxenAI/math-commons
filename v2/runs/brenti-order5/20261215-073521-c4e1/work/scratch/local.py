import random
from fractions import Fraction
random.seed(3)
def det(M):
    M=[[Fraction(x) for x in r] for r in M]; s=len(M); d=Fraction(1)
    for c in range(s):
        p=next((i for i in range(c,s) if M[i][c]!=0),None)
        if p is None: return 0
        if p!=c: M[c],M[p]=M[p],M[c]; d=-d
        d*=M[c][c]
        for i in range(c+1,s):
            f=M[i][c]/M[c][c]
            for j in range(c,s): M[i][j]-=f*M[c][j]
    return d
def polyroots(roots):
    c=[1]
    for r in roots:
        c=[ (c[i] if i<len(c) else 0)*r + (c[i-1] if i>0 else 0) for i in range(len(c)+1)]
    return c  # coefficients of prod (t + r)
worst=None
for trial in range(3000):
    n=random.randint(4,12)
    # row n has degree n
    roots=[Fraction(random.choice([random.randint(1,50),1])* random.randint(1,50),random.randint(1,50)) for _ in range(n)]
    rows=[polyroots(roots)]
    nn=n
    for s in range(4):
        x=rows[-1]+[0]
        y=[(k+1)*x[k]+((nn+2-k)*x[k-1] if k>0 else 0) for k in range(nn+2)]
        rows.append(y); nn+=1
    for m in range(2,6):
        for k in range(0,n+1):
            M=[[ (rows[i][k+j] if k+j<len(rows[i]) else 0) for j in range(m)] for i in range(m)]
            d=det(M)
            if d<0:
                print("NEG",n,m,k,[float(r) for r in roots]); worst=1; break
        if worst: break
    if worst: break
print("done")
