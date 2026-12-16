import sys
sys.path.insert(0,'scratch')
from coef import coef
from math import factorial
import sympy as sp
# S0 coefficient for gamma=0, see pattern
for which in ('S0',):
  for be in range(0,7):
    for de in range(0,5):
        row=[]
        for al in range(0,5):
            n=al+be+de
            vals=[(c,coef(which,n,c,al,be,0)) for c in range(0,n+1)]
            vals=[(c,v) for c,v in vals if v]
            row.append((al,vals))
        print("be",be,"de",de,row)
