import sys; sys.path.insert(0,'scratch')
from common import *
D=table(20)
for h in range(2,13):
    print(h,[int(det([[D[r][c] for c in range(j,j+3)] for r in range(h,h+3)])) for j in range(1,h)])
