r"""Item 3: exact check of the Step 3 leading term (PROOF-DRAFT 5.3, Step 3).
K(a - h tau; x) is computed EXACTLY as a polynomial in h (entries of the cluster columns are the
polynomial piece of M_{a+i} on (a-1,a) composed with 1 - tau_c h; Bareiss over Q[h]).  Its lowest-order
coefficient is compared with
   h^e / ((a-1)! prod_{k<=n0-2} k!) * S(tau) * H_{n0-1}(x),   e = a-1 + (n0-1)(n0-2)/2,
   S(tau) = sum_c (-1)^{c-1} tau_c^{a-1} V(z_{!=c}) = V(z) h_{a-n0}(tau),  z = -tau,
and all lower coefficients must vanish.  n0 = 1..m-1 (task asks for 2..5)."""
import random, itertools, sys
from fractions import Fraction as F
from math import factorial, prod
import flint
from bsp import piece, Mval, polydet, hermite, tofrac, fq, K, Qp
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 3; random.seed(seed)
H_ = Qp([0, 1])
def V(z): return prod((z[j] - z[i]) for i in range(len(z)) for j in range(i + 1, len(z)))
def hcomplete(r, t):
    return sum(prod(t[i] for i in c) for c in itertools.combinations_with_replacement(range(len(t)), r)) if r >= 0 else 0
def S_alt(tau, a):
    z = [-t for t in tau]; n0 = len(tau)
    return sum((-1) ** c * tau[c] ** (a - 1) * V([z[k] for k in range(n0) if k != c]) for c in range(n0))
fails = 0; rows = []
cases = [(5, 7), (6, 8), (7, 11), (6, 7), (7, 10), (8, 13)]
for (m, a) in cases:
    for n0 in range(1, m):
        for trial in range(2 if (m, a) != (8, 13) else 1):
            N = m - n0
            taus = sorted(set(F(random.randint(1, 40), random.randint(1, 9)) for _ in range(n0 + 3)), reverse=True)[:n0]
            while len(taus) < n0:
                taus = sorted(set(taus + [F(random.randint(1, 40), random.randint(1, 9))]), reverse=True)[:n0]
            xs = []; lo = F(a)
            for r in range(1, N + 1):
                hi = F(a + n0 + r - 1)
                while True:
                    x = lo + (hi - lo) * F(random.randint(1, 996), 997)
                    if x.denominator != 1: break
                xs.append(x); lo = x
            # polynomial matrix in h
            Mat = []
            for i in range(m):
                row = [piece(a + i, a - 1)(1 - fq(tc) * H_) for tc in taus]  # columns ordered a-h tau_1 < a-h tau_2 < ...
                row += [Qp([fq(Mval(a + i, x))]) for x in xs]
                Mat.append(row)
            P = polydet(Mat)
            coeffs = [tofrac(c) for c in P.coeffs()]
            low = next(k for k, c in enumerate(coeffs) if c != 0)
            e = a - 1 + (n0 - 1) * (n0 - 2) // 2
            z = [-t for t in taus]
            S1 = S_alt(taus, a); S2 = V(z) * hcomplete(a - n0, taus)
            Hx = hermite(m, a, n0, xs)
            pred = S1 * Hx / (factorial(a - 1) * prod(factorial(k) for k in range(n0 - 1)))
            ok = (low == e) and coeffs[e] == pred and S1 == S2 and S1 > 0
            # independent spot check: P(h) equals K at a small rational h
            hh = F(1, 10 ** 3 * int(max(taus)) + 7)
            pts = [a - hh * t for t in taus] + xs
            ok2 = tofrac(P(fq(hh))) == K(m, a, pts)
            if not (ok and ok2): fails += 1
            rows.append(((m, a), n0, low, e, coeffs[low] == pred, S1 == S2, S1 > 0, Hx > 0, ok2))
            print(f"(m,a)=({m},{a}) n0={n0} N={N} lowest_order={low} e={e} coeff==formula:{coeffs[low]==pred} "
                  f"S_det==V*h:{S1==S2} S>0:{S1>0} H>0:{Hx>0} polyK==K(h):{ok2} deg={P.degree()}", flush=True)
print('LEADTERM seed', seed, 'cases', len(rows), 'fails', fails)
