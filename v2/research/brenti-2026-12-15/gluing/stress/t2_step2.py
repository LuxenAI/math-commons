r"""Item 2: Step 2 of Theorem G (PROOF-DRAFT 5.3): exact identity + region bookkeeping.
For random s in Omega°_{m,a} with N>=1 beyond-points, and j in (q_{n0-1}, a):
  K(s) K1(w u j) = K(s with x1->j) K1(s\q0) + K(s') K1(s\x1),  s' = (s\q0) u {j}
Checks: identity exactly; each configuration lies in the region the proof claims
(Omega°_{m-1,a+1} for the K1 terms, Omega°_{m,a} for K terms, with the stated beyond-counts);
the sign pattern used by the proof; and the full push chain j_c = a - h tau_c down to the cluster
configuration of Step 3."""
import random, sys
from fractions import Fraction as F
from bsp import K
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7; random.seed(seed)

def in_omega_open(s, m, a):
    s = list(s)
    if len(s) != m: return False
    if not (s[0] > 0 and all(s[l] < s[l + 1] for l in range(m - 1))): return False
    if not all(s[l] < a + l for l in range(m)): return False
    if any(sl == a + t for sl in s for t in range(m)): return False
    return True

def rnd_open(lo, hi, den=None):
    den = den or random.choice([7, 97, 1009, 10007, 10 ** 6 + 3])
    mode = random.random()
    if mode < 0.15:  # hug the lower end
        return lo + (hi - lo) * F(1, random.choice([50, 1000, 10 ** 5]))
    if mode < 0.30:  # hug the upper end
        return hi - (hi - lo) * F(1, random.choice([50, 1000, 10 ** 5]))
    while True:
        v = lo + (hi - lo) * F(random.randint(1, den - 1), den)
        if lo < v < hi: return v

def sample(m, a):
    n0 = random.randint(1, m - 1); N = m - n0
    # beyond points: x_r in (x_{r-1}, a+n0+r-1), non-integer
    xs = []
    lo = F(a)
    for r in range(1, N + 1):
        hi = F(a + n0 + r - 1)
        # pick a unit cell to avoid integers
        while True:
            x = rnd_open(lo, hi)
            if x.denominator != 1: break
        xs.append(x); lo = x
    qs = sorted(set(rnd_open(F(0), F(a)) for _ in range(n0)))
    while len(qs) < n0:
        qs = sorted(set(qs + [rnd_open(F(0), F(a))]))
    return qs, xs

stats = dict(samples=0, id_fail=0, region_fail=0, sign_fail=0, chain_fail=0, Kneg=0)
for (m, a) in [(4, 5), (5, 7), (6, 8), (7, 11)]:
    for it in range(150 if m < 7 else 80):
        qs, xs = sample(m, a); n0, N = len(qs), len(xs)
        s = qs + xs
        assert in_omega_open(s, m, a)
        j = rnd_open(qs[-1], F(a))
        q0, x1 = qs[0], xs[0]
        w = [p for p in s if p not in (q0, x1)]
        c_wj = sorted(w + [j]); c_sq0 = [p for p in s if p != q0]; c_sx1 = [p for p in s if p != x1]
        c_push = sorted(qs + [j] + xs[1:]); c_sp = sorted(qs[1:] + [j] + xs)
        # region bookkeeping
        ok = (in_omega_open(c_wj, m - 1, a + 1) and in_omega_open(c_sq0, m - 1, a + 1) and in_omega_open(c_sx1, m - 1, a + 1)
              and in_omega_open(c_push, m, a) and sum(1 for p in c_push if p > a) == N - 1
              and in_omega_open(c_sp, m, a) and sum(1 for p in c_sp if p > a) == N and c_sp[-N:] == xs)
        if not ok: stats['region_fail'] += 1; print('REGION FAIL', m, a, s, j)
        Ks, K1wj, Kpush, K1sq0, Ksp, K1sx1 = (K(m, a, s), K(m - 1, a + 1, c_wj), K(m, a, c_push),
                                             K(m - 1, a + 1, c_sq0), K(m, a, c_sp), K(m - 1, a + 1, c_sx1))
        if Ks * K1wj != Kpush * K1sq0 + Ksp * K1sx1: stats['id_fail'] += 1; print('ID FAIL', m, a, s, j)
        if not (K1wj > 0 and K1sq0 > 0 and K1sx1 > 0 and Kpush > 0): stats['sign_fail'] += 1; print('SIGN', m, a, s, j)
        if Ks <= 0: stats['Kneg'] += 1; print('K<=0 !!', m, a, s, Ks)
        # full push chain with j_c = a - h tau_c
        taus = sorted([F(random.randint(1, 50), random.randint(1, 7)) for _ in range(n0)], reverse=True)
        while len(set(taus)) < n0: taus = sorted([F(random.randint(1, 50), random.randint(1, 7)) for _ in range(n0)], reverse=True)
        h = (F(a) - qs[-1]) / (2 * taus[0]) / random.choice([1, 10, 1000])
        cur = list(qs)
        for c in range(n0):
            jc = a - h * taus[c]
            assert jc > cur[-1]
            nxt = cur[1:] + [jc]
            if not in_omega_open(nxt + xs, m, a): stats['chain_fail'] += 1; print('CHAIN REGION', m, a)
            if K(m, a, nxt + xs) <= 0: stats['chain_fail'] += 1; print('CHAIN K<=0', m, a, nxt + xs)
            cur = nxt
        stats['samples'] += 1
    print((m, a), stats, flush=True)
print('STEP2 seed', seed, stats)
