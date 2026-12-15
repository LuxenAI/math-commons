import sys,itertools; sys.path.insert(0,'scratch')
from common import *
D=table(20)
for h in range(3,9):
    f=[D[h][c] for c in range(0,h+2)]; g=[D[h+1][c] for c in range(0,h+2)]
    ncol=h+5; rows=[]
    for s in range(4):
        rows.append([f[c-s] if 0<=c-s<len(f) else 0 for c in range(ncol)])
        rows.append([g[c-s] if 0<=c-s<len(g) else 0 for c in range(ncol)])
    bad=0
    for k in (2,3,4):
        for R in itertools.combinations(range(len(rows)),k):
            for C in itertools.combinations(range(ncol),k):
                if det([[rows[r][c] for c in C] for r in R])<0: bad+=1
    print(h,"bad",bad)
