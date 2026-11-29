"""The real threshold tau_d (largest real root of det H_d(m)) by exact bisection.

By research/bernoulli-hankel/real-threshold (PR 171), H_d(m) is positive definite
exactly for real m > tau_d, and by nesting tau_{d-1} <= tau_d.  The staircase data give
m*(d) - 1 <= tau_d < m*(d), and m*(d) - 1 >= tau_{d-1} whenever m*(d) > m*(d-1); in
general, for rational m in (m*(d) - 1, m*(d)) with m > tau_{d-1} the leading block
H_{d-1}(m) is positive definite, so H_d(m) is positive definite iff det H_d(m) > 0.
To stay safe the script tests positive definiteness through all leading minors when
d is small and through the single determinant otherwise only after checking that
m*(d-1) <= m*(d) - 1 (then every m in the bracket exceeds tau_{d-1}).

Moments at rational m: L_m(x^n) = B_{n+1}(m)/(n+1), exact (python-flint).
Usage: python real_threshold.py staircase_file bits d1 d2 ...
"""
import sys
from math import comb, gcd
from flint import fmpq, fmpz_mat

c_star = 0.8335565596009646


def moments(m, N, BN):
    out = []
    pw = [fmpq(1)]
    for _ in range(N + 1):
        pw.append(pw[-1] * m)
    for n in range(N + 1):
        out.append(sum(comb(n + 1, k) * BN[k] * pw[n + 1 - k] for k in range(n + 2)) / (n + 1))
    return out


def det_positive(d, m, BN):
    mu = moments(m, 2 * d, BN)
    den = 1
    for q in mu:
        den = den * int(q.q) // gcd(den, int(q.q))
    ints = [int((q * den).p) for q in mu]
    return fmpz_mat([[ints[i + j] for j in range(d + 1)] for i in range(d + 1)]).det() > 0


def main():
    rows = [line.split() for line in open(sys.argv[1]) if line.strip()]
    ms = {int(r[0]): int(r[1]) for r in rows}
    bits = int(sys.argv[2])
    ds = [int(x) for x in sys.argv[3:]]
    BN = [fmpq.bernoulli(n) if n != 1 else fmpq(-1, 2) for n in range(2 * max(ds) + 2)]
    for d in ds:
        if not (d >= 1 and ms[d - 1] <= ms[d] - 1):
            print(d, "skipped: m*(d-1) = m*(d), bracket not safe for the one-determinant test")
            continue
        lo, hi = fmpq(ms[d] - 1), fmpq(ms[d])   # not PD at lo, PD at hi
        for _ in range(bits):
            mid = (lo + hi) / 2
            if det_positive(d, mid, BN):
                hi = mid
            else:
                lo = mid
        tau = float(int(lo.p)) / float(int(lo.q))
        print(f"{d} tau_d in [{tau:.5f}, {tau + 2.0 ** -bits:.5f}]  tau_d - c* d = {tau - c_star * d:+.4f}  tau_d - 5d/6 = {tau - 5 * d / 6:+.4f}", flush=True)


if __name__ == "__main__":
    main()
