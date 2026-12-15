"""Simulated-annealing / hill-climb on the relative margin of 3x3 minors of d.
Signs decided exactly (Python ints); the objective is
   score = log(det/perm) + K*log(c)        (det>0; det<=0 would be reported immediately)
with K in {0,3}; perm = sum of |Leibniz terms| (all entries >= 0).
State: 2<=a<b<c<=H, 1<=x<=a-1, x<y<=b-1, y<z<=c-1 (all other minors are exactly 0).
Optional constraint 'nonconsec': require b-a>=2 or c-b>=2.
Usage: lsearch.py SEED H K CONSTRAINT RESTARTS ITERS OUT.json"""
import sys, json, math, random, time
from dtab import table_rec
seed, H, K, cons, R, IT, out = (int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4],
                                int(sys.argv[5]), int(sys.argv[6]), sys.argv[7])
rng = random.Random(seed)
D = table_rec(H)
def valid(s):
    a, b, c, x, y, z = s
    if not (2 <= a < b < c <= H and 1 <= x <= a-1 and x < y <= b-1 and y < z <= c-1): return False
    if cons == "nonconsec" and b-a < 2 and c-b < 2: return False
    if cons == "wide" and c-a < 10: return False
    return True
def minor(s):
    a, b, c, x, y, z = s
    A, B, C = D[a], D[b], D[c]
    m1 = B[y]*C[z]-B[z]*C[y]; p1 = B[y]*C[z]+B[z]*C[y]
    m2 = A[y]*C[z]-A[z]*C[y]; p2 = A[y]*C[z]+A[z]*C[y]
    m3 = A[y]*B[z]-A[z]*B[y]; p3 = A[y]*B[z]+A[z]*B[y]
    det = A[x]*m1 - B[x]*m2 + C[x]*m3
    perm = A[x]*p1 + B[x]*p2 + C[x]*p3
    return det, perm
negs = []; evals = 0
def score(s):
    global evals
    evals += 1
    det, perm = minor(s)
    if det < 0:
        negs.append([list(s), str(det)])
        return -1e9
    if det == 0:
        return -1e8   # nontrivial zero (perm>0 inside region) -> flag
    return math.log(det) - math.log(perm) + K*math.log(s[2])
def rand_state():
    while True:
        c = rng.randint(3, H); a, b = sorted(rng.sample(range(2, c), 2))
        x = rng.randint(1, a-1); y = rng.randint(x+1, b-1) if x+1 <= b-1 else None
        if y is None or y+1 > c-1: continue
        z = rng.randint(y+1, c-1)
        s = (a, b, c, x, y, z)
        if valid(s): return s
def perturb(s):
    s = list(s)
    k = rng.choice([1, 1, 2, 3, 6])
    if k == 6:  # shift all rows and/or all cols together
        dr = rng.choice([-1, 1]) * rng.choice([1, 1, 2, 5, 20])
        dc = rng.choice([-1, 0, 1]) * rng.choice([1, 1, 2, 5])
        s = [s[0]+dr, s[1]+dr, s[2]+dr, s[3]+dc, s[4]+dc, s[5]+dc]
    else:
        for i in rng.sample(range(6), k):
            s[i] += rng.choice([-1, 1]) * rng.choice([1, 1, 1, 2, 3, 5, 10, 30])
    return tuple(s)
t0 = time.time()
best_all = (1e18, None); runs = []
for r in range(R):
    s = rand_state(); f = score(s); bs, bf = s, f
    T0 = 2.0
    for it in range(IT):
        T = T0 * (1 - it/IT) + 1e-3
        t = perturb(s)
        if not valid(t): continue
        g = score(t)
        if g < f or rng.random() < math.exp(-(g - f)/T):
            s, f = t, g
            if f < bf: bs, bf = s, f
    det, perm = minor(bs)
    runs.append([list(bs), bf, str(det), str(perm)])
    if bf < best_all[0]: best_all = (bf, list(bs), str(det), str(perm))
res = dict(seed=seed, H=H, K=K, constraint=cons, restarts=R, iters=IT, evaluations=evals,
           negatives=negs[:50], n_negative=len(negs), best=best_all, runs=runs, seconds=round(time.time()-t0, 1))
json.dump(res, open(out, "w"))
print(json.dumps({k: v for k, v in res.items() if k not in ("runs",)})[:1500])
for rr in sorted(runs, key=lambda q: q[1])[:8]: print(rr[0], rr[1])
