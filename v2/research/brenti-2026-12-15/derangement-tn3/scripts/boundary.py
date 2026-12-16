"""Among minors (all rows<=N) with det>0 whose 3x3 submatrix contains at least one zero entry,
find min det/perm per largest row c (exact det; float ratio for ranking)."""
import sys, json
from dtab import table_rec
N = int(sys.argv[1]); D = table_rec(N)
res = {}
for c in range(3, N+1):
    best = (2.0, None)
    for b in range(2, c):
        for a in range(2, b):
            A, B, C = D[a], D[b], D[c]
            for x in range(1, a):
                for y in range(x+1, b):
                    for z in range(y+1, c):
                        M = [[A[x], A[y], A[z]], [B[x], B[y], B[z]], [C[x], C[y], C[z]]]
                        if min(M[0]+M[1]+M[2]) > 0: continue
                        det = (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
                               + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
                        if det <= 0: print("NONPOS", a, b, c, x, y, z, det); continue
                        perm = (M[0][0]*(M[1][1]*M[2][2]+M[1][2]*M[2][1]) + M[0][1]*(M[1][0]*M[2][2]+M[1][2]*M[2][0])
                                + M[0][2]*(M[1][0]*M[2][1]+M[1][1]*M[2][0]))
                        r = det/perm
                        if r < best[0]: best = (r, [[a, b, c], [x, y, z], str(det), str(perm)])
    res[c] = best
    if c % 5 == 0: print(c, best[0], best[1][:2], best[0]*c**2, flush=True)
json.dump(res, open(sys.argv[2], "w"))
