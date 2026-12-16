"""Referee's own cardinal B-spline pieces, built by repeated integration
M_{q+1}(x) = int_{x-1}^{x} M_q(t) dt   (independent of the truncated-power formula used by the draft).
piece(q, j) = sympy Poly in the GLOBAL variable x, equal to M_q on [j, j+1]; zero Poly if j<0 or j>=q."""
import functools
import sympy as sp

x = sp.Symbol('x')
ZERO = sp.Poly(0, x, domain='QQ')


@functools.lru_cache(maxsize=None)
def piece(q, j):
    if j < 0 or j >= q:
        return ZERO
    if q == 1:
        return sp.Poly(1, x, domain='QQ')
    # M_q on [j,j+1] = int_{x-1}^{j} M_{q-1}|_{[j-1,j]} + int_{j}^{x} M_{q-1}|_{[j,j+1]}
    left = piece(q - 1, j - 1).integrate()
    right = piece(q - 1, j).integrate()
    xm1 = sp.Poly(x - 1, x, domain='QQ')
    part1 = left.eval(j) - left.compose(xm1)
    part2 = right - right.eval(j)
    return sp.Poly(part1 + part2, x, domain='QQ')


def M(q, val):
    val = sp.Rational(val)
    if val < 0 or val >= q:
        return sp.Integer(0)
    j = int(sp.floor(val))
    return piece(q, j).eval(val)


def Mder(q, val, r, side):
    """r-th derivative of M_q at val using the piece on the given side ('L' or 'R')."""
    val = sp.Rational(val)
    j = int(sp.floor(val))
    if side == 'L' and val == j:
        j -= 1
    p = piece(q, j)
    return p.diff((x, r)).eval(val) if r > 0 else p.eval(val)


def det(rows):
    return sp.Matrix(rows).det(method='bareiss')


def K(m, a, pts):
    pts = sorted(sp.Rational(p) for p in pts)
    return det([[M(a + i, p) for p in pts] for i in range(m)])


def K1(m, a, pts):
    """det of U_1 = (M_{a+1}..M_{a+m-1}) at m-1 points."""
    pts = sorted(sp.Rational(p) for p in pts)
    return det([[M(a + i, p) for p in pts] for i in range(1, m)])


if __name__ == "__main__":
    # sanity: agree with truncated-power formula, partition of unity of shifts, symmetry, smoothness
    from math import comb, factorial
    def tp(q, v):
        v = sp.Rational(v)
        return sum((-1) ** i * comb(q, i) * (v - i) ** (q - 1) for i in range(q + 1) if v - i > 0) / sp.Integer(factorial(q - 1))
    import random
    rng = random.Random(1)
    for _ in range(400):
        q = rng.randint(2, 13)
        v = sp.Rational(rng.randint(1, 1000 * q - 1), 1000)
        assert M(q, v) == tp(q, v), (q, v)
        assert M(q, v) == M(q, q - v)
    for q in range(2, 14):
        for kn in range(1, q):
            for r in range(0, q - 1):  # C^{q-2}
                assert Mder(q, kn, r, 'L') == Mder(q, kn, r, 'R'), (q, kn, r)
            assert Mder(q, kn, q - 1, 'L') != Mder(q, kn, q - 1, 'R')
    print("mybs: pieces agree with truncated powers on 400 random rationals; symmetry ok; C^{q-2} exactly, jump in order q-1, q<=13")
