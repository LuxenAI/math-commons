import sys; sys.path.insert(0,'scratch')
from common import *
D=table(45)
def row(h,c): return D[h][c] if c>=0 else 0
neg=0; mn=None
for h in range(2,40):
    for j in range(1,h):
        f=lambda c: row(h,c); g=lambda c: row(h+1,c)
        cols=[j,j+1,j+2]
        X=[(j+3-c)*g(c-1)+(c-j)*g(c) for c in cols]
        W=det([[f(c) for c in cols],[g(c) for c in cols],X])
        H2=det([[f(c) for c in cols],[g(c) for c in cols],[g(c-1) for c in cols]])
        if W<0: neg+=1; 
        if H2>0:
            r=W/H2
            if mn is None or r<mn[0]: mn=(r,h,j)
print("neg",neg,"min W/H2",float(mn[0]),mn[1:])
