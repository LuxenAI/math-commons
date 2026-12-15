"""Normalised fully-confluent margin profile: min over cells j=1..a-1 (no natural zeros) and
a grid of 65 points per cell of W/prod(col norms) (exact sign, float magnitude)."""
import sys, math
from exact_scan import IntKernel, bareiss, normalised_true
m, alo, ahi = map(int, sys.argv[1:4])
bits = 6
for a in range(alo, ahi + 1):
    ker = IntKernel(m, a, bits)
    best = (math.inf, None)
    for j in range(1, a):
        for k in range(0, (1 << bits) + (0 if j == a - 1 else 1)):
            pat = (j,) * m
            A = ker.matrix(pat, [k] * m)
            d = bareiss(A)
            v = normalised_true(ker, pat, A, d)
            if v < best[0]:
                best = (v, j + k / (1 << bits))
    print(m, a, '%.3e' % best[0], 'at x=%.4f' % best[1], flush=True)
