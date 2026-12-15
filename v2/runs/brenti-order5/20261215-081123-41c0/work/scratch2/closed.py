import sys; sys.path.insert(0,'../scripts')
from eulerian import eulerian_rows, ent
import sympy as sp
E=eulerian_rows(30)
def M(k,r,c): return sp.Matrix(k+1,k+1,lambda i,j: ent(E,r-k+i,c+j)).det()
for k in [1,2]:
  for c in [0,1,2]:
    print(k,c,[M(k,r,c) for r in range(k+c,k+c+9)])
print([sp.factorint(M(2,r,0)) for r in range(2,12)])
