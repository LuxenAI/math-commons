"""Exhaustive exact check of all 3x3 minors of d over rows 0<=a<b<c<=N, cols 0<=x<y<z<=N.
Signs are decided with exact Python ints. Additionally tracks, per largest row c,
  - the number of minors with det == 0 but permanent > 0 (nontrivial zeros),
  - the minimum relative margin det/perm over det > 0 (perm = sum of |Leibniz terms|,
    since all entries are >= 0); the ratio is a float used only for ranking, and the
    minimiser is stored with its exact det and perm.
Minors with z >= c are also enumerated (they are 0 because column z vanishes on rows <= c)
unless --prune is given, in which case they are counted as exact zeros without evaluation."""
import sys, time, json
from dtab import table_rec

def main(N, out, prune):
    t0 = time.time()
    D = table_rec(max(N, 2))
    R = [D[h][:N+1] for h in range(N+1)]
    total = neg = zero = nontriv_zero = 0
    pruned = 0
    negs = []
    per_c = {}
    for c in range(N+1):
        rc = R[c]
        best = (2.0, None)
        nz_c = 0
        for b in range(c):
            rb = R[b]
            for a in range(b):
                ra = R[a]
                for z in range(N+1):
                    if prune and z >= c and c >= 1:
                        pruned += z  # y ranges 0..z-1, x<y: total pairs = z(z-1)/2
                        continue
                    for y in range(z):
                        rby, rbz, rcy, rcz, ray, raz = rb[y], rb[z], rc[y], rc[z], ra[y], ra[z]
                        m1 = rby*rcz - rbz*rcy; p1 = rby*rcz + rbz*rcy
                        m2 = ray*rcz - raz*rcy; p2 = ray*rcz + raz*rcy
                        m3 = ray*rbz - raz*rby; p3 = ray*rbz + raz*rby
                        total += y
                        for x in range(y):
                            ax, bx, cx = ra[x], rb[x], rc[x]
                            det = ax*m1 - bx*m2 + cx*m3
                            if det <= 0:
                                if det < 0:
                                    neg += 1
                                    if len(negs) < 50:
                                        negs.append([[a,b,c],[x,y,z],str(det)])
                                else:
                                    zero += 1
                                    if ax*p1 + bx*p2 + cx*p3 > 0:
                                        nontriv_zero += 1; nz_c += 1
                            else:
                                perm = ax*p1 + bx*p2 + cx*p3
                                r = det/perm
                                if r < best[0]:
                                    best = (r, [[a,b,c],[x,y,z],str(det),str(perm)])
        per_c[c] = dict(min_rel=best[0], argmin=best[1], nontrivial_zeros=nz_c)
    # pruned count: for each c, number of (a,b) pairs times number of (x<y<z) with z>=c
    el = time.time() - t0
    res = dict(N=N, prune=prune, minors3_evaluated=total, negative3=neg, zero3=zero,
               nontrivial_zero3=nontriv_zero, positive3=total-neg-zero,
               first_negatives=negs, seconds=round(el,1), per_c=per_c)
    print(json.dumps({k: v for k, v in res.items() if k != 'per_c'}))
    for c in sorted(per_c):
        if per_c[c]['argmin']:
            print(c, per_c[c]['min_rel'], per_c[c]['argmin'][:2], per_c[c]['nontrivial_zeros'])
    if out:
        with open(out, "w") as f: json.dump(res, f, indent=1)

if __name__ == "__main__":
    N = int(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else None
    prune = "--prune" in sys.argv
    main(N, out, prune)
