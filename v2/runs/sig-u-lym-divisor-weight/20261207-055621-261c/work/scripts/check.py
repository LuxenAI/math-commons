import json, itertools, sys
c=json.load(open(sys.argv[1]))
E=[6,4,3,2,1]
divs=list(itertools.product(*[range(e+1) for e in E]))
assert 2**6*3**4*5**3*7**2*11==349272000
Nk=[sum(1 for d in divs if sum(d)==k) for k in range(17)]
assert c["rank_sizes"]==Nk
for k in range(16):
    L=c["levels"][k]; assert L["k"]==k
    row={d:0 for d in divs if sum(d)==k}; col={d:0 for d in divs if sum(d)==k+1}
    for x,y,w in L["edges"]:
        x=tuple(x); y=tuple(y)
        assert isinstance(w,int) and w>0 and x in row and y in col
        diff=[b-a for a,b in zip(x,y)]; assert sorted(diff)==[0,0,0,0,1]
        row[x]+=w; col[y]+=w
    assert all(v==Nk[k+1] for v in row.values()) and all(v==Nk[k] for v in col.values())
print("OK", Nk, max(k*n for k,n in enumerate(Nk)))
