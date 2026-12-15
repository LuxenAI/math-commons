r"""Sanity check of the conclusion of GLUING-AE Theorem 7.3 on samples (NOT a proof step).

For each order rho <= RMAX, draws deterministic pseudo-random sorted row sets 0 <= a_1 < ... < a_rho and column sets
0 <= b_1 < ... < b_rho (rows up to AMAX; about half of the samples admissible, b_s <= a_s for all s), computes
det(E(a_i, b_j)) exactly (flint fmpz_mat.det; E from the Eulerian recurrence of s1s2.py), and requires
det >= 0, with det > 0 iff the minor is admissible.  Also every contiguous D_m(n,k) with m <= RMAX and
0 <= k <= n <= NMAX is checked > 0.

Usage: python3 -I -B sanity_minors.py RMAX [SAMPLES_PER_ORDER] [AMAX] [NMAX]
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
from s1s2 import eulerian


def main(rmax, samples=300, amax=60, nmax=40):
    E = eulerian(max(amax, nmax + rmax))

    def Ev(n, k):
        return E[n][k] if 0 <= k <= n else 0
    rng = random.Random(f'sanity_minors {rmax} {samples} {amax} {nmax}')
    bad = 0
    tot = {'admissible': 0, 'inadmissible': 0}
    for rho in range(1, rmax + 1):
        for s in range(samples):
            a = sorted(rng.sample(range(amax + 1), rho))
            if s % 2 == 0:                              # aim for admissible: b_s <= a_s
                b, prev = [], -1
                for x in a:
                    lo = prev + 1
                    if lo > x:
                        break
                    v = rng.randint(lo, min(x, lo + 6))
                    b.append(v)
                    prev = v
                if len(b) < rho:
                    b = sorted(rng.sample(range(amax + 1), rho))
            else:
                b = sorted(rng.sample(range(amax + 1), rho))
            adm = all(bj <= ai for ai, bj in zip(a, b))
            d = int(flint.fmpz_mat([[Ev(ai, bj) for bj in b] for ai in a]).det())
            ok = d > 0 if adm else d == 0
            tot['admissible' if adm else 'inadmissible'] += 1
            if not ok:
                bad += 1
                print(f'*** VIOLATION rho={rho} rows={a} cols={b} det={d} admissible={adm}', flush=True)
    cont = 0
    for m in range(1, rmax + 1):
        for n in range(nmax + 1):
            for k in range(n + 1):
                d = int(flint.fmpz_mat([[Ev(n + i, k + j) for j in range(m)] for i in range(m)]).det())
                cont += 1
                if d <= 0:
                    bad += 1
                    print(f'*** VIOLATION D_{m}({n},{k}) = {d}', flush=True)
    print(f'SANITY minors of E, orders <= {rmax}: {tot["admissible"]} admissible (all > 0 required), '
          f'{tot["inadmissible"]} inadmissible (all = 0 required), rows <= {amax}; {cont} contiguous D_m(n,k) '
          f'(m <= {rmax}, n <= {nmax}, all > 0 required): {"OK" if bad == 0 else f"{bad} VIOLATIONS"}', flush=True)
    return bad == 0


if __name__ == '__main__':
    a = [int(x) for x in sys.argv[1:]]
    sys.exit(0 if main(*a) else 1)
