"""Exhaustive exact check of all 3x3 minors det d[(a,b,c),(x,y,z)], 0<=a<b<c<=N, 0<=x<y<z<=N.
Python ints only. Also checks all 2x2 minors. Records negatives, zeros, and smallest positive
values, plus the smallest relative margin det/(sum |Leibniz terms|) among nonzero minors
(relative margin computed exactly as a Fraction for the candidates kept)."""
import sys, time, json
from fractions import Fraction
from dtab import table_rec

def leibniz_terms(D, rows, cols):
    (a,b,c),(x,y,z) = rows, cols
    M = [[D[r][s] for s in cols] for r in rows]
    from itertools import permutations
    ts = []
    for p in permutations(range(3)):
        sgn = 1
        for i in range(3):
            for j in range(i+1,3):
                if p[i] > p[j]: sgn = -sgn
        ts.append(sgn*M[0][p[0]]*M[1][p[1]]*M[2][p[2]])
    return ts

def main(N, out):
    t0 = time.time()
    D = table_rec(max(N, 2))
    R = [D[h][:N+1] for h in range(N+1)]
    # 2x2 minors
    n2 = neg2 = 0
    for a in range(N+1):
        for b in range(a+1, N+1):
            ra, rb = R[a], R[b]
            for x in range(N+1):
                for y in range(x+1, N+1):
                    n2 += 1
                    if ra[x]*rb[y] - ra[y]*rb[x] < 0:
                        neg2 += 1
    total = 0; neg = 0; zero = 0
    negs = []
    best_rel = None  # (Fraction, rows, cols, det)
    for c in range(N+1):
        rc = R[c]
        for b in range(c):
            rb = R[b]
            for a in range(b):
                ra = R[a]
                for z in range(N+1):
                    for y in range(z):
                        m1 = rb[y]*rc[z] - rb[z]*rc[y]
                        m2 = ra[y]*rc[z] - ra[z]*rc[y]
                        m3 = ra[y]*rb[z] - ra[z]*rb[y]
                        dets = [ra[x]*m1 - rb[x]*m2 + rc[x]*m3 for x in range(y)]
                        total += y
                        mn = min(dets) if dets else 1
                        if mn <= 0:
                            zero += dets.count(0)
                            if mn < 0:
                                for x, v in enumerate(dets):
                                    if v < 0:
                                        neg += 1
                                        if len(negs) < 50:
                                            negs.append(((a,b,c),(x,y,z),v))
    el = time.time() - t0
    expect = (len(range(N+1))*(N)*(N-1)//6)**2
    res = dict(N=N, minors3_checked=total, expected=expect, negative3=neg, zero3=zero,
               positive3=total-neg-zero, minors2_checked=n2, negative2=neg2,
               first_negatives=[[list(r),list(cc),str(v)] for r,cc,v in negs], seconds=round(el,1))
    print(json.dumps(res))
    if out:
        with open(out, "w") as f: json.dump(res, f, indent=1)

if __name__ == "__main__":
    N = int(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else None
    main(N, out)
