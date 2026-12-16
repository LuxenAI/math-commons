"""Extend the exhaustive box: every row triple a<b<c with CLO<=c<=CHI, every column triple
(all that can be nonzero by the support lemma in rowscan.py; the rest are exactly 0).
Usage: boxext.py CLO CHI OUT.json"""
import sys, json, time
from dtab import table_rec
from rowscan import scan_rows
clo, chi, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
D = table_rec(chi)
t0 = time.time()
tot = neg = zer = 0; negs = []; per_c = {}
for c in range(clo, chi+1):
    best = (2.0, None); nc = 0
    for b in range(c):
        for a in range(b):
            n, ng, z, bst, arg = scan_rows(D, a, b, c, negs)
            tot += n; neg += ng; zer += z; nc += n
            if bst < best[0]: best = (bst, [[a, b, c], list(arg)])
    per_c[c] = dict(evaluated=nc, min_rel=best[0], argmin=best[1])
    print(c, nc, best, round(time.time()-t0, 1), flush=True)
res = dict(c_range=[clo, chi], minors_evaluated=tot, negative=neg, nontrivial_zero=zer,
           negatives=[[list(r), list(cc), str(v)] for r, cc, v in negs], per_c=per_c,
           seconds=round(time.time()-t0, 1))
json.dump(res, open(out, "w"))
print(json.dumps({k: v for k, v in res.items() if k != "per_c"}))
