# m-coefficients of Phi_{k,d,c} in lambda (monomial symmetric basis)
import sys, itertools
from fractions import Fraction as Fr
from functools import lru_cache
k=int(sys.argv[1]); dmax=int(sys.argv[2]); VERB=len(sys.argv)>3
def Wmat(d,i,size):
    # W_i = B_{d+1}...B_{d+i}, as dict of rows; size columns
    W=[[1 if a==b else 0 for b in range(size)] for a in range(size)]
    for s in range(1,i+1):
        n=d+s
        B=[[0]*size for _ in range(size)]
        for j in range(size):
            if j<=n: B[j][j]=j+1
            if j+1<size and j+1<=n: B[j][j+1]=n-j   # B[k-1,k]=n-k+1
        W=[[sum(W[a][x]*B[x][b] for x in range(size)) for b in range(size)] for a in range(size)]
    return W
def det(M):
    M=[[Fr(x) for x in r] for r in M]; n=len(M); dd=Fr(1)
    for c in range(n):
        p=next((i for i in range(c,n) if M[i][c]!=0),None)
        if p is None: return 0
        if p!=c: M[c],M[p]=M[p],M[c]; dd=-dd
        dd*=M[c][c]
        for i in range(c+1,n):
            f=M[i][c]/M[c][c]
            for j in range(c,n): M[i][j]-=f*M[c][j]
    return dd
def subsets_by_size(q):
    return [S for S in itertools.combinations(range(k+1),q)]
minrat=None
for d in range(1,dmax+1):
    size=d+k+2
    Ws=[Wmat(d,i,size) for i in range(k+1)]
    for c in range(0,d+1):
        # D(s) for s tuple: row i uses a_{d-s_i}=e_{s_i}; entry W_i[d-s_i][c+l]
        Dcache={}
        def D(s):
            if s in Dcache: return Dcache[s]
            M=[[Ws[i][d-s[i]][c+l] if 0<=d-s[i] else 0 for l in range(k+1)] for i in range(k+1)]
            v=det(M); Dcache[s]=v; return v
        # enumerate types n_0..n_{k+1}
        for n in itertools.product(range(d+1),repeat=k+2):
            if sum(n)!=d: continue
            # N(s) = [x^s] prod_q e_q^{n_q}: dynamic programming over columns
            dist={tuple([0]*(k+1)):1}
            for q in range(k+2):
                for _ in range(n[q]):
                    nd={}
                    for s,v in dist.items():
                        for S in itertools.combinations(range(k+1),q):
                            t=list(s)
                            for x in S: t[x]+=1
                            t=tuple(t); nd[t]=nd.get(t,0)+v
                    dist=nd
            coef=sum(v*D(s) for s,v in dist.items())
            if coef<0: print("NEG",d,c,n,coef)
            if VERB and coef!=0: print(d,c,n,coef)
print("done")
