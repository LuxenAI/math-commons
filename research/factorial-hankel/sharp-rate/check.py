"""Replay the model-kernel and tapered-polynomial identities in rational arithmetic."""

from fractions import Fraction as F
from math import comb


def pollaczek(degree):
    polynomials = [[F(1)]]
    for k in range(degree):
        nxt = [F(0)] + [2 * x for x in polynomials[k]]
        if k:
            for i, x in enumerate(polynomials[k - 1]):
                nxt[i] -= k * x
        polynomials.append([x / (k + 1) for x in nxt])
    return polynomials


def sech_moments(degree):
    # The moment generating function of sech(pi*t) is 1/cos(s/2).
    moments = [F(1)] + [F(0)] * degree
    for k in range(2, degree + 1, 2):
        moments[k] = -sum(
            F((-1) ** (j // 2) * comb(k, j), 2**j) * moments[k - j]
            for j in range(2, k + 1, 2)
        )
    return moments


def norm_squared(poly, moments, shift):
    terms = [(i, x) for i, x in enumerate(poly) if x]
    return sum(x * y * moments[i + j + shift] for i, x in terms for j, y in terms)


def value(poly, t):
    v = F(0)
    for c in reversed(poly):
        v = v * t + c
    return v


def check(n, polys, moments):
    harmonic = [F(0)]
    for j in range(n + 1):
        harmonic.append(harmonic[-1] + F(1, j + 1))
    L = harmonic[-1]
    taper = [(L - hj) / L for hj in harmonic]
    g = [F(comb(2*j, j), 4**j) for j in range(n + 1)]
    qpoly = [F(0)] * (2*n + 1)
    for j in range(n + 1):
        p = polys[2*j]
        for i, coeff in enumerate(p):
            qpoly[i] += taper[j] * p[0] * coeff

    assert sum(taper[j] / (j + 1) for j in range(n + 1)) == (
        L**2 + sum(F(1, k*k) for k in range(1, n + 2))
    ) / (2*L)
    assert qpoly[0] == sum(b * v**2 for b, v in zip(taper, g))
    assert qpoly[0] >= L/8
    norm = norm_squared(qpoly, moments, 0)
    second = norm_squared(qpoly, moments, 2)
    assert norm == sum(b*b*v*v for b, v in zip(taper, g)) <= L
    assert second == sum(
        ((2*j + 1) * g[j] * (taper[j] - taper[j+1]) / 2)**2 for j in range(n + 1)
    ) <= 1/L

    for t in (F(0), F(1, 100)/L, -F(1, 100)/L, F(2, 3)):
        u, v = F(1), F(0)
        kernel = F(0)
        for j, gj in enumerate(g):
            hj = 1/((2*j + 1)*gj)
            even = value(polys[2*j], t)
            odd = value(polys[2*j + 1], t)
            assert (-1)**j * gj * u == even
            v += 2*t*gj**2*u
            assert (-1)**j * hj * v == odd
            u -= 2*t*hj**2*v
            kernel += even**2 + (odd**2 if j < n else 0)
        if abs(t) <= F(1, 100)/L:
            assert kernel <= 7*L


if __name__ == '__main__':
    max_n = 20
    polynomials = pollaczek(2*max_n + 1)
    moments = sech_moments(4*max_n + 2)
    for n in range(max_n + 1):
        check(n, polynomials, moments)
    print(f'Paired recurrence, local kernel samples and both tapered norms passed for n=0..{max_n}.')
