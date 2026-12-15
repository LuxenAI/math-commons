import sympy as sp, itertools
def minor(A,R,C): return A.extract(sorted(R),sorted(C)).det() if R else 1
ok=True
for p in (2,3):
    n=p+1
    A=sp.Matrix(n,n+1,lambda i,j: sp.Symbol('a%d_%d'%(i,j)))
    # Stage 1: rows rset = 0..p (p+1 rows), interior r = k (1<=k<=p-1), columns beta = 0..p-1, beta' = first p-1
    rset=list(range(p+1)); beta=list(range(p)); bp=beta[:-1]
    first,last=rset[0],rset[-1]
    for r in rset[1:-1]:
        L=minor(A,[x for x in rset if x!=r],beta)*minor(A,[x for x in rset if x not in (first,last)],bp)
        R=minor(A,[x for x in rset if x!=first],beta)*minor(A,[x for x in rset if x not in (r,last)],bp) \
         +minor(A,[x for x in rset if x!=last],beta)*minor(A,[x for x in rset if x not in (first,r)],bp)
        ok&= sp.expand(L-R)==0
    # Stage 2: columns cset = 0..p (p+1 columns), interior c, rows alpha = 0..p-1, alpha' = last p-1 rows
    B=sp.Matrix(p,p+1,lambda i,j: sp.Symbol('b%d_%d'%(i,j)))
    cset=list(range(p+1)); alpha=list(range(p)); ap=alpha[1:]
    f,l=cset[0],cset[-1]
    for c in cset[1:-1]:
        L=minor(B,alpha,[x for x in cset if x!=c])*minor(B,ap,[x for x in cset if x not in (f,l)])
        R=minor(B,alpha,[x for x in cset if x!=f])*minor(B,ap,[x for x in cset if x not in (c,l)]) \
         +minor(B,alpha,[x for x in cset if x!=l])*minor(B,ap,[x for x in cset if x not in (f,c)])
        ok&= sp.expand(L-R)==0
print("identities hold:",ok)
