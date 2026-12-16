import sys; sys.path.insert(0,'scratch')
from common import *
D=table(30)
def row(h,c): return D[h][c] if c>=0 else 0
neg=0
for h in range(2,22):
    for j in range(1,h):
        f=lambda c: row(h,c); g=lambda c: row(h+1,c)
        cols=[j,j+1,j+2]
        H1=det([[f(c) for c in cols],[g(c) for c in cols],[f(c-1) for c in cols]])
        H2=det([[f(c) for c in cols],[g(c) for c in cols],[g(c-1) for c in cols]])
        R=det([[f(c) for c in cols],[g(c) for c in cols],[(c-j)*(g(c)-g(c-1)) for c in cols]])
        M=det([[row(h+i,c) for c in cols] for i in range(3)])
        assert M==(h+1)*H1+(h+2-j)*H2+R
        if H1<0 or H2<0: neg+=1; print("Hneg",h,j,H1,H2)
        if h in (8,15) : print(h,j,float(H1),float(H2),float(R),float(M))
print(neg)
