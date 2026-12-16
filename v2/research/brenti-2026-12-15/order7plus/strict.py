r"""S1 and S2 for the orders certified by the G-chains, with kernel offset theta = a0 (MANUSCRIPT Section 5,
order-6 ADDENDUM Section 3).

  S1:  K_{m,theta}(sigma, sigma+1, ..., sigma+m-1) > 0 for sigma in {1/2, 3/2, ..., theta-1/2} and every m <= r.
       (Implied by G*(m,theta): the staircase lies in Omega°_{m,theta}; G*(r,theta) gives G*(m,theta) for
       m <= r by closure.  Recomputed exactly here anyway, with two evaluators.)
  S2:  D_m(n,k) = det(E(n+i, k+j))_{i,j<m} > 0 for 0 <= k <= n <= theta-2 and every m <= r (the range not
       covered by R1), and also for theta-2 < n <= theta-2+EXTRA as an extra sanity range.  Two exact
       determinant routes: flint fmpz_mat.det and a pure-Python fraction-free Bareiss.
  W:   the window inequality of ADDENDUM Section 3.1 for theta-1 <= n <= theta+300, 0 <= k <= n:
       sigma = min(k+1, theta) - 1/2 lies in Sigma_theta and h = k + 1/2 - sigma satisfies 0 <= h <= p-1,
       p = n+2-theta.  (A general argument; checked here only as a guard against index slips.)

Usage: python3 -I -B strict.py r theta [EXTRA]   ->  certs/strict_r{r}_t{theta}.json
"""
import sys, os, json
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
from core import M_exact, M_exact_cdb, frac_det


def eulerian_table(nmax):
    """E(n,k) for 0 <= n <= nmax, all k (0 outside 0..n), by the recurrence L0, and by a brute-force
    descent count for n <= 7 (cross-check)."""
    E = [[1]]
    for n in range(1, nmax + 1):
        prev = E[-1]
        row = []
        for k in range(n + 1):
            a = prev[k] if k < len(prev) else 0
            b = prev[k - 1] if k - 1 >= 0 else 0
            row.append((k + 1) * a + (n - k + 1) * b)
        E.append(row)
    from itertools import permutations
    for n in range(0, 8):
        cnt = [0] * (n + 1)
        for p in permutations(range(n + 1)):
            cnt[sum(1 for i in range(n) if p[i] > p[i + 1])] += 1
        assert cnt == E[n], n
    return E


def Ev(E, n, k):
    return E[n][k] if 0 <= k <= n else 0


def bareiss_int(A):
    A = [row[:] for row in A]
    n = len(A)
    sign, prev = 1, 1
    for p in range(n - 1):
        if A[p][p] == 0:
            sw = next((i for i in range(p + 1, n) if A[i][p] != 0), None)
            if sw is None:
                return 0
            A[p], A[sw] = A[sw], A[p]
            sign = -sign
        for i in range(p + 1, n):
            for j in range(p + 1, n):
                A[i][j] = (A[p][p] * A[i][j] - A[i][p] * A[p][j]) // prev
        prev = A[p][p]
    return sign * A[n - 1][n - 1]


def main(r, theta, extra=10):
    nmax_req = theta - 2
    nmax = nmax_req + extra
    E = eulerian_table(nmax + r)
    out = {'r': r, 'theta': theta, 'S2_required_nmax': nmax_req, 'S2_checked_nmax': nmax}
    # ---- S2
    s2 = {}
    allpos = True
    nvals = 0
    for m in range(1, r + 1):
        rows = []
        for n in range(0, nmax + 1):
            vals = []
            for k in range(0, n + 1):
                A = [[Ev(E, n + i, k + j) for j in range(m)] for i in range(m)]
                d1 = int(flint.fmpz_mat(A).det())
                d2 = bareiss_int(A)
                assert d1 == d2
                if d1 <= 0:
                    allpos = False
                nvals += 1
                vals.append(d1)
            if n <= nmax_req:
                rows.append({'n': n, 'D': [str(v) for v in vals]})
        s2[str(m)] = rows
    out['S2_required_values'] = s2
    out['S2_all_positive'] = allpos
    out['S2_count'] = nvals
    # ---- S1
    s1 = {}
    allpos1 = True
    for m in range(1, r + 1):
        vals = []
        for i in range(theta):
            sigma = Fraction(2 * i + 1, 2)
            rows1 = [[M_exact(theta + a, sigma + l) for l in range(m)] for a in range(m)]
            rows2 = [[M_exact_cdb(theta + a, sigma + l) for l in range(m)] for a in range(m)]
            v1, v2 = frac_det(rows1), frac_det(rows2)
            assert v1 == v2
            if v1 <= 0:
                allpos1 = False
            vals.append({'sigma': str(sigma), 'K': str(v1)})
        s1[str(m)] = vals
    out['S1_values'] = s1
    out['S1_all_positive'] = allpos1
    # S1 at sigma = theta - 1/2 equals prod_l M_{theta+l}(1/2) (triangular staircase; "S1-tri", ADDENDUM 3.1)
    tri = True
    for m in range(1, r + 1):
        prod = Fraction(1)
        for l in range(m):
            prod *= M_exact(theta + l, Fraction(1, 2))
        tri &= (Fraction(s1[str(m)][-1]['K']) == prod)
    out['S1_last_equals_diagonal_product'] = tri
    # ---- window
    okw = True
    for n in range(theta - 1, theta + 301):
        p = n + 2 - theta
        for k in range(0, n + 1):
            sigma = Fraction(2 * min(k + 1, theta) - 1, 2)
            h = k + Fraction(1, 2) - sigma
            okw &= (Fraction(1, 2) <= sigma <= theta - Fraction(1, 2)) and h.denominator == 1 and 0 <= h <= p - 1
    out['window_ok'] = okw
    out['pass'] = allpos and allpos1 and tri and okw
    return out


if __name__ == '__main__':
    r, theta = int(sys.argv[1]), int(sys.argv[2])
    extra = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    res = main(r, theta, extra)
    here = os.path.dirname(os.path.abspath(__file__))
    fn = os.path.join(here, 'certs', f'strict_r{r}_t{theta}.json')
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'STRICT r={r} theta={theta}: S2 all > 0 for m<={r}, n<={res["S2_checked_nmax"]} '
          f'({res["S2_count"]} minors): {res["S2_all_positive"]}; S1 all > 0: {res["S1_all_positive"]}; '
          f'S1 at sigma = theta-1/2 equals the diagonal product: {res["S1_last_equals_diagonal_product"]}; window: {res["window_ok"]}; '
          f'PASS={res["pass"]}', flush=True)
