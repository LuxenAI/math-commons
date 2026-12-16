"""referee3 round 2: own exact check of supplement/L4-PROOF.md (Appendix L4), written from the
proof text only. Run from order-kernel/: nice python3 -I -B referee3/round2/my_l4_check.py
Checks, in exact arithmetic (int/Fraction):
  (a) (P3) at random rationals, on knots and on dyadic points, p=1..10, with M_p from (F1);
  (b) Lemma 3.2: M_p(y-j) = sum_i A^(r)_{j,i} M_p(2^r y - i), A^(r) built as the r-fold matrix product;
  (c) the Section 5 assembly at the minimal r: det C equals the reduced Cauchy-Binet sum over
      i_l in S_l, every term is >= 0, and (where affordable) the full sum over m-subsets of W;
      points generic / on integer knots / on dyadic knots / clustered, shifts with gaps, p=1..7;
  (d) Remark 6.4 reorientation of G_{p,k} and its sign;
  (e) Remark 6.3: half-integer shifts give minors >= 0; a negative 3x3 minor for shifts in (1/3)Z.
"""
import random, itertools, sys, time
from fractions import Fraction as Fr
from math import comb, factorial, floor, ceil

T0 = time.time(); N = 0; BAD = 0
def ok(c, msg):
    global N, BAD
    N += 1
    if not c:
        BAD += 1; print('FAIL', msg)

def M(q, x):
    x = Fr(x)
    if x < 0 or x >= q: return Fr(0)
    return sum((-1) ** i * comb(q, i) * (x - i) ** (q - 1) for i in range(q + 1) if x >= i) / factorial(q - 1)

def det(A):
    A = [[Fr(v) for v in r] for r in A]; n = len(A); d = Fr(1)
    for k in range(n):
        p = next((i for i in range(k, n) if A[i][k] != 0), None)
        if p is None: return Fr(0)
        if p != k: A[k], A[p] = A[p], A[k]; d = -d
        d *= A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            if f:
                for j in range(k, n): A[i][j] -= f * A[k][j]
    return d

rng = random.Random(1512)

# (a) two-scale relation, every real point (rational samples incl. knots and dyadics)
for p in range(1, 11):
    pts = [Fr(rng.randint(-40, 40 * p), 40) for _ in range(120)] + [Fr(k, 2) for k in range(-2, 2 * p + 3)] \
          + [Fr(k, 4) for k in range(-1, 4 * p + 2)]
    for x in pts:
        ok(M(p, x) == Fr(1, 2 ** (p - 1)) * sum(comb(p, k) * M(p, 2 * x - k) for k in range(p + 1)), f'P3 p={p} x={x}')
# half-open convention matters only for p=1 and is consistent
ok(M(1, 0) == 1 and M(1, 1) == 0 and M(1, Fr(1, 2)) == 1, 'M1 half-open')

# refinement rows: A^(r) as dict row j -> {i: value}, by explicit matrix products of A
def Arow(p, r, j):
    row = {j: Fr(1)}
    for _ in range(r):
        new = {}
        for i, v in row.items():
            for k in range(p + 1):
                new[2 * i + k] = new.get(2 * i + k, 0) + v * Fr(comb(p, k), 2 ** (p - 1))
        row = {i: v for i, v in new.items() if v != 0}
    return row

# (b) Lemma 3.2 identity
for p in range(1, 8):
    for r in range(0, 5):
        for _ in range(25):
            y = Fr(rng.randint(-50, 50 * (p + 2)), rng.choice([1, 2, 4, 8, 16, 3, 7, 50]))
            j = rng.randint(-3, p + 3)
            row = Arow(p, r, j)
            ok(min(row) == 2 ** r * j and max(row) == 2 ** r * j + (2 ** r - 1) * p, 'support')
            ok(M(p, y - j) == sum(v * M(p, 2 ** r * y - i) for i, v in row.items()), f'L3.2 p={p} r={r}')

# (c) assembly of Section 5
def config(m, p, kind):
    if kind == 'generic':
        ys = sorted(set(Fr(rng.randint(-20, 20 * (p + 3)), 20) for _ in range(m)))
    elif kind == 'knots':
        ys = sorted(rng.sample(range(-2, p + 6), m)); ys = [Fr(v) for v in ys]
    elif kind == 'dyadic':
        ys = sorted(set(Fr(rng.randint(-8, 8 * (p + 3)), 8) for _ in range(m)))
    else:  # clustered
        base = Fr(rng.randint(0, 10 * p), 10)
        ys = [base + Fr(l, 64) for l in range(m)]
    js = sorted(rng.sample(range(-3, p + 8), len(ys)))
    return ys, js

def minor_A(p, r, J, S, rows):
    return det([[rows[j].get(i, 0) for i in S] for j in J])

ncases = 0; nfull = 0
for p in range(1, 8):
    for m in range(1, 6):
        for kind in ('generic', 'knots', 'dyadic', 'clustered'):
            for _ in range(4 if m >= 4 else 6):
                ys, js = config(m, p, kind)
                m2 = len(ys)
                if m2 < 1: continue
                C = [[M(p, y - j) for j in js] for y in ys]
                dC = det(C)
                ok(dC >= 0, f'TN p={p} {ys} {js}')
                if m2 == 1: r = 0
                else:
                    delta = min(ys[l + 1] - ys[l] for l in range(m2 - 1)); r = 0
                    while 2 ** r * delta < p: r += 1
                rows = {j: Arow(p, r, j) for j in js}
                Sl = [list(range(floor(2 ** r * y - p) + 1, floor(2 ** r * y) + 1)) for y in ys]
                for l in range(m2 - 1):
                    ok(max(Sl[l]) < min(Sl[l + 1]), 'Lemma 4 separation')
                # reduced Cauchy-Binet sum
                tot = Fr(0)
                for I in itertools.product(*Sl):
                    f = 1
                    for l in range(m2): f *= M(p, 2 ** r * ys[l] - I[l])
                    if f == 0: continue
                    a = minor_A(p, r, js, I, rows)
                    ok(f >= 0 and a >= 0, 'term >= 0'); tot += f * a
                ok(tot == dC, f'reduced CB p={p} kind={kind}')
                # full sum over m-subsets of W when affordable
                W = sorted(set().union(*[set(rows[j]) for j in js]))
                if comb(len(W), m2) <= 3000:
                    full = Fr(0)
                    for S in itertools.combinations(W, m2):
                        dF = det([[M(p, 2 ** r * y - i) for i in S] for y in ys])
                        a = minor_A(p, r, js, S, rows)
                        ok(dF >= 0 and a >= 0, 'full term >= 0'); full += dF * a
                    ok(full == dC, 'full CB'); nfull += 1
                ncases += 1
print('assembly cases', ncases, 'full-sum cases', nfull)

# (d) Remark 6.4: G_{p,k}(s) = det[M_p(y'_l - j'_r)], y'_l=-s_{m-1-l}, j'_r=-(k+m-r)
for _ in range(300):
    p = rng.randint(1, 7); m = rng.randint(1, 5); k = rng.randint(-2, 8)
    s = sorted(set(Fr(rng.randint(-10, 80), rng.choice([1, 2, 5, 10])) for _ in range(m))); m = len(s)
    G = det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
    yp = [-s[m - 1 - l] for l in range(m)]; jp = [-(k + m - r) for r in range(m)]
    ok(all(yp[i] < yp[i + 1] for i in range(m - 1)) and all(jp[i] < jp[i + 1] for i in range(m - 1)), 'orient')
    ok(G == det([[M(p, yp[l] - jp[r]) for r in range(m)] for l in range(m)]) and G >= 0, 'Remark 6.4')

# (e) Remark 6.3: half-integer shifts TN (sample); (1/3)Z counterexample exists
for _ in range(1500):
    p = rng.randint(1, 6); m = rng.randint(2, 4)
    ys = sorted(set(Fr(rng.randint(-10, 10 * (p + 2)), 10) for _ in range(m)))
    js = sorted(set(Fr(rng.randint(-4, 2 * p + 4), 2) for _ in range(len(ys))))
    if len(js) != len(ys): continue
    ok(det([[M(p, y - j) for j in js] for y in ys]) >= 0, 'half-Z')
found = None
for p in (1, 2):
    for _ in range(20000):
        ys = sorted(set(Fr(rng.randint(0, 12 * (p + 1)), 12) for _ in range(3)))
        js = sorted(set(Fr(rng.randint(-3, 3 * (p + 1)), 3) for _ in range(3)))
        if len(ys) < 3 or len(js) < 3: continue
        d = det([[M(p, y - j) for j in js] for y in ys])
        if d < 0: found = (p, ys, js, d); break
    if found: break
ok(found is not None, '(1/3)Z negative control'); print('(1/3)Z negative minor:', found)

print(f'TOTAL {N} checks, {BAD} failures, {time.time() - T0:.1f} s')
sys.exit(1 if BAD else 0)
