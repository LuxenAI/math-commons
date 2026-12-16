r"""Sanity checks (NOT part of any proof):

  1. The recorded exact negatives of K_{m,a} in ../order5/order-kernel/hunter/witnesses_final.json with
     m >= 6 are re-evaluated with core.M_exact (and the Cox-de Boor evaluator) and must be < 0.  Every chain
     run here at such an (m,a) must fail (it does: certs/chain_m6_a7.json, chain_m7_a10.json, chain_m8_a12.json).
  2. K_{m,a0} > 0 at deterministic random exact points of Omega°_{m,a0} for the certified targets, including
     clustered configurations (below-points near a0, beyond-points just above a0 and near the upper bounds).

Usage: python3 -I -B sanity_K.py m:a0 [m:a0 ...]
"""
import sys, os, json, random
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from core import M_exact, M_exact_cdb, frac_det


def K(m, a, s, ev=M_exact):
    return frac_det([[ev(a + i, s[l]) for l in range(m)] for i in range(m)])


def in_omega_open(m, a, s):
    if not all(0 < s[0] and s[l] < s[l + 1] for l in range(m - 1)):
        return False
    if not all(s[l] < a + l for l in range(m)):
        return False
    return all(not (x.denominator == 1 and a <= x <= a + m - 1) for x in s)


def random_point(m, a, rng):
    while True:
        kind = rng.randint(0, 3)
        nb = rng.randint(0, m - 1)                       # number of beyond-points
        n0 = m - nb
        if kind == 0:      # generic
            low = sorted(Fraction(rng.randint(1, a * 4096 - 1), 4096) for _ in range(n0))
        else:              # cluster just below a
            h = Fraction(1, rng.choice([16, 256, 4096]))
            low = sorted(a - h * Fraction(rng.randint(1, 4095), 4096) for _ in range(n0))
        hi = []
        for r in range(1, nb + 1):
            ub = a + n0 + r - 1
            lo = hi[-1] if hi else Fraction(a)
            if kind == 2:
                x = lo + (ub - lo) * Fraction(rng.randint(4000, 4095), 4096)   # near the upper bound
            else:
                x = lo + (ub - lo) * Fraction(rng.randint(1, 4095), 4096)
            hi.append(x)
        s = low + hi
        if in_omega_open(m, a, s):
            return s


def main(targets):
    ok = True
    wit = json.load(open(os.path.join(here, '..', 'order5', 'order-kernel', 'hunter', 'witnesses_final.json')))
    nneg = 0
    for w in wit:
        if w['m'] >= 6:
            s = [Fraction(x) for x in w['s']]
            v = K(w['m'], w['a'], s)
            assert v == K(w['m'], w['a'], s, M_exact_cdb)
            good = v < 0 and v == Fraction(w['K'])
            ok &= good
            nneg += 1
            print(f'witness K_{{{w["m"]},{w["a"]}}} < 0 recomputed: {good}')
    for (m, a0) in targets:
        rng = random.Random(7919 * m + a0)
        bad = 0
        n = 300
        for _ in range(n):
            s = random_point(m, a0, rng)
            if K(m, a0, s) <= 0:
                bad += 1
        ok &= bad == 0
        print(f'K_{{{m},{a0}}} at {n} exact Omega° points (generic and clustered): K <= 0 at {bad}')
    print('SANITY:', 'OK' if ok else 'PROBLEM')


if __name__ == '__main__':
    main([tuple(map(int, t.split(':'))) for t in sys.argv[1:]])
