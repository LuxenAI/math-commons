import sys; sys.path.insert(0,'../scripts')
from eulerian import eulerian_rows, ent
from fractions import Fraction as Fr
import math
N=int(sys.argv[1]); k=int(sys.argv[2])
E=eulerian_rows(N)
def det(M):
    M=[[Fr(x) for x in r] for r in M]; n=len(M); d=Fr(1)
    for c in range(n):
        p=next((i for i in range(c,n) if M[i][c]!=0),None)
        if p is None: return 0
        if p!=c: M[c],M[p]=M[p],M[c]; d=-d
        d*=M[c][c]
        for i in range(c+1,n):
            f=M[i][c]/M[c][c]
            for j in range(c,n): M[i][j]-=f*M[c][j]
    return d
worst=[]
for r in range(k,N+1):
    for c in range(0,r-k+1):
        M=det([[ent(E,r-k+i,c+j) for j in range(k+1)] for i in range(k+1)])
        diag=1
        for i in range(k+1): diag*=E[r-k+i][c+i]
        rel=float(M/diag)
        worst.append((rel,r,c))
        if M<=0: print("NONPOS",r,c)
worst.sort()
print(worst[:15])
# print rel along r=N
print([ (c, '%.3e'%float(det([[ent(E,N-k+i,c+j) for j in range(k+1)] for i in range(k+1)])/math.prod(E[N-k+i][c+i] for i in range(k+1)))) for c in range(0,N-k+1)])
