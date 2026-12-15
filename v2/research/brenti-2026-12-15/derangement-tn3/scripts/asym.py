"""Consecutive rows (c-2,c-1,c), all column triples inside a window [w0,w1] around 0.31c:
exact signs, min det/perm, and c^3*min to see whether the scaled margin tends to a positive constant."""
import json, sys
sys.set_int_max_str_digits(0)
from itertools import combinations
from dtab import table_rec
CS = [100, 200, 300, 400, 500, 600, 700, 800, 1000, 1200]
D = table_rec(max(CS))
out = []
for c in CS:
    a, b = c-2, c-1
    w0, w1 = int(0.315*c) - 16, int(0.315*c) + 16
    best = (2.0, None, None, None); neg = 0; n = 0
    for x, y, z in combinations(range(w0, w1+1), 3):
        M = [[D[r][s] for s in (x, y, z)] for r in (a, b, c)]
        det = (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
               + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
        perm = (M[0][0]*(M[1][1]*M[2][2]+M[1][2]*M[2][1]) + M[0][1]*(M[1][0]*M[2][2]+M[1][2]*M[2][0])
                + M[0][2]*(M[1][0]*M[2][1]+M[1][1]*M[2][0]))
        n += 1
        if det < 0: neg += 1
        r = det/perm
        if r < best[0]: best = (r, (x, y, z), det, perm)
    rec = dict(c=c, window=[w0, w1], evaluated=n, negative=neg, min_rel=best[0], argmin=best[1],
               scaled=best[0]*c**3, det_digits=len(str(best[2])), det_mod_1e12=best[2] % 10**12)
    out.append(rec); print(rec, flush=True)
json.dump(out, open(sys.argv[1], "w"))
