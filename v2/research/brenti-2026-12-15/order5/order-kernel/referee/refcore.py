"""Referee's own exact B-spline / kernel helpers (standard library only).

B-spline pieces are built by exact integration  M_{q+1}(x) = int_{x-1}^{x} M_q(t) dt
(neither Cox-de Boor nor truncated powers), and then cross-checked against the
truncated-power formula and the Eulerian recurrence.
"""
from fractions import Fraction as Fr
from math import comb, factorial, floor


def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pscale(p, c):
    return [c * x for x in p]


def pint(p):
    """antiderivative vanishing at 0"""
    return [Fr(0)] + [x / (k + 1) for k, x in enumerate(p)]


def peval(p, u):
    s = Fr(0)
    for x in reversed(p):
        s = s * u + x
    return s


def build_pieces(qmax):
    """PIECE[q][c] = power coefficients in u of M_q(c+u), u in [0,1), c = 0..q-1."""
    PIECE = {1: {0: [Fr(1)]}}
    for q in range(1, qmax):
        I = {c: pint(PIECE[q][c]) for c in range(q)}
        new = {}
        for c in range(q + 1):
            p = [Fr(0)]
            if c - 1 in I:                      # int_{c-1+u}^{c} M_q = I_{c-1}(1) - I_{c-1}(u)
                p = padd(p, [peval(I[c - 1], Fr(1))])
                p = padd(p, pscale(I[c - 1], -1))
            if c in I:                          # int_c^{c+u} M_q = I_c(u)
                p = padd(p, I[c])
            new[c] = p
        PIECE[q + 1] = new
    return PIECE


PIECE = build_pieces(48)


def M(q, x):
    x = Fr(x)
    c = floor(x)
    if c < 0 or c >= q:
        return Fr(0)
    return peval(PIECE[q][c], x - c)


def M_trunc(q, x):
    """truncated-power formula, (y)_+^0 = [y >= 0]"""
    x = Fr(x)
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if y >= 0:
            s += (-1) ** i * comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / factorial(q - 1)


def det_bareiss(A):
    """exact integer/Fraction determinant (fraction-free Bareiss on Fractions)"""
    A = [[Fr(x) for x in r] for r in A]
    n = len(A)
    sign = 1
    prev = Fr(1)
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if sw is None:
                return Fr(0)
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def K(m, a, s):
    return det_bareiss([[M(a + i, s[l]) for l in range(m)] for i in range(m)])


_E = {}


def E(n, k):
    if k < 0 or k > n or n < 0:
        return 0
    if n == 0:
        return 1
    key = (n, k)
    if key not in _E:
        _E[key] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return _E[key]


def selftest():
    # Eulerian rows
    assert [E(3, k) for k in range(4)] == [1, 11, 11, 1]
    assert [E(2, k) for k in range(3)] == [1, 4, 1]
    # pieces vs truncated power at many rational points
    for q in range(1, 20):
        for num in range(0, 4 * (q + 1) + 1):
            x = Fr(num, 4) - Fr(1, 3)
            assert M(q, x) == M_trunc(q, x), (q, x)
            # symmetry (q >= 2), support
            if q >= 2:
                assert M(q, x) == M(q, q - x)
    # E(N,k) = (N+1)! M_{N+2}(k+1), all integer k (including outside 0..N)
    for N in range(0, 40):
        for k in range(-3, N + 4):
            assert E(N, k) == factorial(N + 1) * M(N + 2, k + 1), (N, k)
    return True


if __name__ == '__main__':
    print('selftest', selftest())
