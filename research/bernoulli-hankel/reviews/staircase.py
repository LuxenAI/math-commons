"""Smallest integer m with H_d(m) positive definite, for every d <= D (exact).

H_d(m) = (B_{i+j+1}(m)/(i+j+1))_{i,j=0..d}.  Two facts make one determinant per
step enough:
  nesting:      H_{d-1}(m) is the leading block of H_d(m);
  monotonicity: H_d(m+1) = H_d(m) + v v^T with v = (m^i)_i.
So the set {(d, m): H_d(m) > 0} is closed under d -> d-1 and m -> m+1, and with
m*(d) the smallest such m (m*(-1) := 1):
  m*(d) = min{ m >= m*(d-1) : det H_d(m) > 0 }.
Proof: for m >= m*(d-1) the leading block H_{d-1}(m) is positive definite, so
H_d(m) is positive definite iff det H_d(m) > 0; for m < m*(d-1) it is not.

Moments are computed as power sums plus Bernoulli numbers,
  L_m(x^n) = sum_{j<m} j^n + B_{n+1}/(n+1),
with the Bernoulli numbers from the Akiyama-Tanigawa recurrence (checked against
FLINT's own).  Determinants are exact (python-flint, integer matrices).

Usage: python staircase.py D [d_start m_start]
Output: one line per d: d, m*(d), signs of the determinants examined.
"""
import sys
from math import gcd
from flint import fmpq, fmpz, fmpz_mat


def bernoulli_numbers(N):
    """B_0..B_N with B_1 = -1/2, by Akiyama-Tanigawa."""
    out = []
    A = []
    for m in range(N + 1):
        A.append(fmpq(1, m + 1))
        for j in range(m, 0, -1):
            A[j - 1] = j * (A[j - 1] - A[j])
        out.append(A[0])
    out[1] = -out[1]
    return out


def moments(m, N, BN, powsum):
    """L_m(x^n) for n = 0..N; powsum[n] = sum_{j<m} j^n (j = 0 contributes for n = 0 only)."""
    return [fmpq(powsum[n]) + BN[n + 1] / (n + 1) for n in range(N + 1)]


def det_sign(mu, d):
    den = 1
    for n in range(2 * d + 1):
        q = int(mu[n].q)
        den = den * q // gcd(den, q)
    rows = [[int((mu[i + j] * den).p) for j in range(d + 1)] for i in range(d + 1)]
    D = fmpz_mat(rows).det()
    return (D > 0) - (D < 0)


def main():
    D = int(sys.argv[1])
    N = 2 * D
    BN = bernoulli_numbers(N + 1)
    assert all(BN[n] == fmpq.bernoulli(n) for n in range(N + 2)), "Bernoulli numbers disagree with FLINT"
    d0, m = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    # power sums for the current m
    powsum = [sum(j ** n for j in range(m)) if n else m for n in range(N + 1)]
    for d in range(d0, D + 1):
        signs = []
        while True:
            s = det_sign(moments(m, 2 * d, BN, powsum), d)
            signs.append(s)
            if s > 0:
                break
            for n in range(N + 1):  # m -> m + 1
                powsum[n] += m ** n if n else 1
            m += 1
        print(d, m, "".join("+" if s > 0 else ("0" if s == 0 else "-") for s in signs), flush=True)


if __name__ == "__main__":
    main()
