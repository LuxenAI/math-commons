r"""Step 4 bookkeeping of Theorem G (PROOF-DRAFT 5.3), exact.
n0 = 1:  H_0(x) = det[U_1(x_1..x_N)] must equal K_{m-1,a+1}(x) with x in Omega°_{m-1,a+1};
n0 = 2:  H_1(x) = det[U_1(a), U_1(x)] must equal K_{m-1,a+1}(a, x_1, ..) with (a,x) in Omega°_{m-1,a+1}.
n0 >= 3: x must lie in the region quantified in (C): a<x_1<..<x_N, x_r<a+n0+r-1, x_r non-integer.
For random s in Omega°_{m,a} (x = beyond-points of s) all of this is checked exactly, together with
the positivity the proof takes from (B) (n0 = 1, 2) and the sign of H (n0 >= 3).
Usage: python3 t9_step4.py SEED"""
import sys, random
from fractions import Fraction as F
from bsp import K, hermite

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 5
random.seed(seed)


def in_omega_open(s, m, a):
    s = list(s)
    if len(s) != m or not (s[0] > 0 and all(s[l] < s[l + 1] for l in range(m - 1))):
        return False
    if not all(s[l] < a + l for l in range(m)):
        return False
    return not any(sl == a + t for sl in s for t in range(m))


def rq(lo, hi):
    den = random.choice([7, 97, 1009, 100003])
    mode = random.random()
    if mode < .15:
        return lo + (hi - lo) / random.choice([50, 1000, 10 ** 5])
    if mode < .3:
        return hi - (hi - lo) / random.choice([50, 1000, 10 ** 5])
    return lo + (hi - lo) * F(random.randint(1, den - 1), den)


def random_omega_open(m, a):
    """uniform-ish random point of Omega°_{m,a} (rejection), any n0."""
    while True:
        s = []
        lo = F(0)
        for l in range(m):
            hi = F(a + l)
            v = rq(lo, hi)
            s.append(v); lo = v
        if in_omega_open(s, m, a):
            return s


stats = dict(samples=0, by_n0={}, id_fail=0, region_fail=0, sign_fail=0, C_region_fail=0)
for (m, a) in [(4, 5), (5, 7), (6, 8), (7, 11), (8, 13)]:
    for it in range(300 if m < 8 else 150):
        s = random_omega_open(m, a)
        xs = [p for p in s if p > a]
        n0 = m - len(xs)
        stats['by_n0'][n0] = stats['by_n0'].get(n0, 0) + 1
        if len(xs) == 0:
            continue
        stats['samples'] += 1
        Hv = hermite(m, a, n0, xs)
        if n0 == 1:
            cfg = xs
            ok_reg = in_omega_open(cfg, m - 1, a + 1)
            ok_id = Hv == K(m - 1, a + 1, cfg)
        elif n0 == 2:
            cfg = [F(a)] + xs
            ok_reg = in_omega_open(cfg, m - 1, a + 1)
            ok_id = Hv == K(m - 1, a + 1, cfg)
        else:
            ok_reg = (xs[0] > a and all(xs[r] < xs[r + 1] for r in range(len(xs) - 1))
                      and all(xs[r] < a + n0 + r for r in range(len(xs)))      # x_{r+1} < a+n0+(r+1)-1
                      and all(x.denominator != 1 for x in xs))
            ok_id = True
            if not ok_reg:
                stats['C_region_fail'] += 1
        if not ok_reg:
            stats['region_fail'] += 1; print('REGION', m, a, s)
        if not ok_id:
            stats['id_fail'] += 1; print('ID', m, a, s)
        if Hv <= 0:
            stats['sign_fail'] += 1; print('H<=0', m, a, n0, xs, Hv)
    print((m, a), stats, flush=True)
print('STEP4 seed', seed, stats)
