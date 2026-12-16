r"""S2 (an input of GLUING-AE Theorem 7.3) and S1 (cross-check only, not an input: GLUING-AE Proposition 7.2)
for the chain (r, theta).  Definitions as in ../order7plus/ADDENDUM.md sections 1 and 4:

  E(n,k) = A(n+1,k) = #{permutations of {1..n+1} with exactly k descents}  (0 for k > n or k < 0);
  D_m(n,k) = det(E(n+i, k+j))_{0<=i,j<m}.
  S2(r,theta): D_m(n,k) > 0 for every 1 <= m <= r and 0 <= k <= n <= theta - 2   (ADDENDUM 4.2).
      Margin: the same for theta - 2 < n <= theta - 2 + EXTRA (overlaps the range n >= theta-1 of ADDENDUM 4.1;
      not a proof step).
  S1(r,theta): K_{m,theta}(s^sigma) > 0, s^sigma = (sigma, sigma+1, ..., sigma+m-1), for every m <= r and every
      sigma in Sigma_theta = {1/2, 3/2, ..., theta-1/2}; these are exactly the staircase points s* = s^sigma,
      sigma = min(k+1, theta) - 1/2 (k >= 0), used by the window of ADDENDUM 4.1 (all of Sigma_theta occurs).
  Window guard: for theta-1 <= n <= theta+300 and 0 <= k <= n, sigma lies in Sigma_theta and
      h = k + 1/2 - sigma is an integer with 0 <= h <= p-1, p = n+2-theta (ADDENDUM 4.1 step 3).

Routes: E by the recurrence E(n,k) = (k+1)E(n-1,k) + (n+1-k)E(n-1,k-1), checked against a brute-force descent
count for n <= 7; determinants by flint fmpz_mat.det and by a pure-Python fraction-free Bareiss (must agree).
K by truncated powers (bsp.M_tp) and by Cox-de Boor (bsp.M_cdb), determinants by flint fmpq_mat and by
Fraction Gaussian elimination (must agree); at sigma = theta - 1/2 the value must equal prod_l M_{theta+l}(1/2)
(the matrix is triangular there).

Usage: python3 -I -B s1s2.py r theta [EXTRA]  -> certs/s1s2_r{r}_t{theta}.json
"""
import sys, os, json, time
from fractions import Fraction
from itertools import permutations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
from bsp import M_tp, M_cdb, int_bareiss_det, fmpq_det, frac_gauss_det

HERE = os.path.dirname(os.path.abspath(__file__))


def eulerian(nmax):
    E = [[1]]
    for n in range(1, nmax + 1):
        prev = E[-1]
        E.append([(k + 1) * (prev[k] if k < len(prev) else 0) + (n + 1 - k) * (prev[k - 1] if k >= 1 else 0)
                  for k in range(n + 1)])
    for n in range(0, 8):                                     # brute force: permutations of n+1 letters
        cnt = [0] * (n + 1)
        for p in permutations(range(n + 1)):
            cnt[sum(p[i] > p[i + 1] for i in range(n))] += 1
        assert cnt == E[n], f'Eulerian recurrence disagrees with the descent count at n={n}'
    return E


def run(r, theta, extra=10, log=print):
    E = eulerian(theta - 2 + extra + r)

    def Ev(n, k):
        return E[n][k] if 0 <= k <= n else 0
    out = {'kind': 'S2 (input) and S1 (cross-check) of the chain', 'r': r, 'theta': theta,
           'S2_required_nmax': theta - 2, 'S2_margin_nmax': theta - 2 + extra}
    # ---- S2
    req, req_ok, marg_ok, nreq, nmarg = {}, True, True, 0, 0
    minpos = None
    for m in range(1, r + 1):
        rows = []
        for n in range(0, theta - 2 + extra + 1):
            vals = []
            for k in range(n + 1):
                A = [[Ev(n + i, k + j) for j in range(m)] for i in range(m)]
                d1 = int(flint.fmpz_mat(A).det())
                d2 = int_bareiss_det(A)
                assert d1 == d2, 'determinant routes disagree'
                if n <= theta - 2:
                    nreq += 1
                    req_ok &= d1 > 0
                else:
                    nmarg += 1
                    marg_ok &= d1 > 0
                vals.append(d1)
            if n <= theta - 2:
                rows.append({'n': n, 'D': [str(v) for v in vals]})
        req[str(m)] = rows
    out['S2_values_required'] = req
    out['S2_count_required'] = nreq
    out['S2_count_required_formula'] = r * theta * (theta - 1) // 2
    out['S2_required_all_positive'] = req_ok
    out['S2_count_margin'] = nmarg
    out['S2_margin_all_positive'] = marg_ok
    log(f'S2 r={r} theta={theta}: {nreq} required values (n <= {theta - 2}) all > 0: {req_ok}; '
        f'margin {nmarg} values ({theta - 1} <= n <= {theta - 2 + extra}) all > 0: {marg_ok}', flush=True)
    # ---- S1
    s1, s1_ok, tri_ok = {}, True, True
    for m in range(1, r + 1):
        vals = []
        for i in range(theta):
            sigma = Fraction(2 * i + 1, 2)
            v1 = fmpq_det([[M_tp(theta + a, sigma + l) for l in range(m)] for a in range(m)])
            v2 = frac_gauss_det([[M_cdb(theta + a, sigma + l) for l in range(m)] for a in range(m)])
            assert v1 == v2, 'S1 routes disagree'
            s1_ok &= v1 > 0
            vals.append({'sigma': str(sigma), 'K': str(v1)})
        prod = Fraction(1)
        for l in range(m):
            prod *= M_cdb(theta + l, Fraction(1, 2))
        tri_ok &= Fraction(vals[-1]['K']) == prod
        s1[str(m)] = vals
    out['S1_values'] = s1
    out['S1_count'] = r * theta
    out['S1_all_positive'] = s1_ok
    out['S1_last_equals_triangular_product'] = tri_ok
    log(f'S1 r={r} theta={theta}: {r * theta} staircase values all > 0: {s1_ok}; '
        f'sigma = theta-1/2 equals prod_l M_(theta+l)(1/2): {tri_ok}', flush=True)
    # ---- window guard
    okw = True
    for n in range(theta - 1, theta + 301):
        p = n + 2 - theta
        for k in range(n + 1):
            sigma = Fraction(2 * min(k + 1, theta) - 1, 2)
            h = k + Fraction(1, 2) - sigma
            okw &= Fraction(1, 2) <= sigma <= theta - Fraction(1, 2) and h.denominator == 1 and 0 <= h <= p - 1
    out['window_guard_ok'] = okw
    out['pass_S2'] = req_ok and nreq == out['S2_count_required_formula']
    out['pass_S1_crosscheck'] = s1_ok and tri_ok
    out['pass'] = out['pass_S2'] and out['pass_S1_crosscheck'] and okw and marg_ok
    return out


if __name__ == '__main__':
    r, theta = int(sys.argv[1]), int(sys.argv[2])
    extra = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    t0 = time.time()
    res = run(r, theta, extra)
    fn = os.path.join(HERE, 'certs', f's1s2_r{r}_t{theta}.json')
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'S1S2 (r={r}, theta={theta}): S2 {"PASS" if res["pass_S2"] else "FAIL"}, '
          f'margin {"PASS" if res["S2_margin_all_positive"] else "FAIL"}, '
          f'S1 cross-check {"PASS" if res["pass_S1_crosscheck"] else "FAIL"}, window {res["window_guard_ok"]} '
          f'-> {os.path.relpath(fn, HERE)} [{time.time() - t0:.1f}s]', flush=True)
    sys.exit(0 if res['pass'] else 1)
