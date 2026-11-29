"""Inertia of H_d(m) from the signs of the leading principal minors det H_k(m), k <= D.
n_-(H_k(m)) = number of sign changes in 1, det H_0(m), ..., det H_k(m) when none vanishes."""
import sys
from math import gcd
from flint import fmpq, fmpz_mat

def bern(N):
    return [fmpq.bernoulli(n) if n != 1 else fmpq(-1, 2) for n in range(N + 2)]

def moments(m, N, BN):
    out = []
    for n in range(N + 1):
        if m >= 0:
            s = sum(j ** n for j in range(m)) if n else m
        else:
            s = -sum(j ** n for j in range(m, 0)) if n else m
        out.append(fmpq(s) + BN[n + 1] / (n + 1))
    return out

def minor_signs(m, D, BN):
    mu = moments(m, 2 * D, BN)
    den = 1
    for q in mu:
        den = den * int(q.q) // gcd(den, int(q.q))
    ints = [int((q * den).p) for q in mu]
    signs = []
    for k in range(D + 1):
        Dk = fmpz_mat([[ints[i + j] for j in range(k + 1)] for i in range(k + 1)]).det()
        signs.append((Dk > 0) - (Dk < 0))
    return signs

D = int(sys.argv[1]); M0 = int(sys.argv[2]); M1 = int(sys.argv[3])
BN = bern(2 * D)
table = {}
for m in range(M0, M1 + 1):
    s = minor_signs(m, D, BN)
    assert all(s), ("zero minor", m)
    neg, prev, row = 0, 1, []
    for k in range(D + 1):
        if s[k] != prev:
            neg += 1
        prev = s[k]
        row.append(neg)
    table[m] = row
print("n_-(H_d(m)); rows m, columns d = 0..%d" % D)
for m in range(M0, M1 + 1):
    print(f"{m:4d} " + " ".join(f"{x:2d}" for x in table[m]))
