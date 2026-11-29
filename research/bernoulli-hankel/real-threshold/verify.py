#!/usr/bin/env python3
"""Exact rational checks for the shifted-junction Bernoulli Hankel bound."""
from fractions import Fraction as Q
from math import comb, factorial, isqrt


def sqrt_lower(value):
    """Truncate sqrt(value) downwards to six decimal places."""
    scale = 10**6
    return Q(isqrt(value.numerator * scale**2 // value.denominator), scale)


def series_upper_bounds(terms=50):
    # For a decreasing f, sum_{j>N} f(j) <= integral from N to infinity.
    y = Q(4 * terms - 1, 2)
    sigma2 = 1 / (2 * y)
    sigma52 = 1 / (3 * y * sqrt_lower(y))
    for j in range(1, terms + 1):
        x = Q(4 * j - 1, 2)
        sigma2 += 1 / x**2
        sigma52 += 1 / (x**2 * sqrt_lower(x))
    return sigma52, sigma2


def check_bounds():
    c = Q("0.894")
    pi_lower = Q("3.14")    # Archimedes' 223/71 lower bound for pi.
    sqrt2_upper = Q("1.415")
    sqrtc_lower = Q("0.945")
    sig52, sig2 = Q("0.441"), Q("0.636")
    exact52, exact2 = series_upper_bounds()
    assert exact52 < sig52 and exact2 < sig2
    assert pi_lower < Q(223, 71)
    assert sqrt2_upper**2 > 2 and sqrtc_lower**2 < c
    assert Q("0.9") - Q(1, 2 * 89) > c
    assert Q("0.9") - Q(1, 2 * 3600) - Q(1, 60**2) > c
    assert sum(Q(1, k) for k in range(1, 90)) < 6

    for harmonic_ratio, top, lead_bound, rest_bound in [
        (Q(1), Q(4), Q("0.021"), Q("0.52")),
        (Q(6, 89), Q(90, 89)**2, Q("0.0141"), Q("0.283")),
    ]:
        lead = sqrt2_upper * sig52 * (2 + harmonic_ratio) / (pi_lower**4 * sqrtc_lower)
        rest = (8 * (2 + harmonic_ratio) / (pi_lower**4 * c**2)
                + sig2 / (pi_lower**3 * c) + top / (pi_lower**3 * c**3))
        assert lead < lead_bound and rest < rest_bound
    assert Q("0.283") / 89 < Q("0.01")

    s_upper = Q(163, 500)
    beta = Q("0.987")
    assert s_upper**2 > 1 - c and 2 / s_upper > 6
    assert sum(Q(6**j, factorial(j)) for j in range(14)) > 400
    assert (1 + s_upper) / (1 - s_upper) * Q(401, 800) < beta
    assert beta**-2 > 1 + Q(1, 40)
    assert 4 * Q(11, 10)**2 / (pi_lower**3 * c**3) < Q("0.22")
    assert 4 * Q(90, 89)**2 / (pi_lower**3 * c**3) < Q("0.19")
    sqrt10_upper = Q(19, 6)
    assert sqrt10_upper**2 > 10
    assert Q("0.021") * 3 + Q("0.52") < 1
    assert Q("0.021") * 10 + Q("0.52") / 10 + Q("0.22") * sqrt10_upper < 1
    assert Q("0.0141") < Q(1, 60) and Q("0.01") + Q("0.19") * sqrt10_upper < 1
    for d in [1, 2, 7, 10, 89, 100, 301]:
        for i in range(1, d + 1):
            assert Q(comb(2*d-1, d-i), comb(2*d-1, d)) == (
                (1 + Q(i, d)) * Q(comb(2*d, d-i), comb(2*d, d))
            )


def bernoulli_numbers(n):
    values = [Q(1)]
    for k in range(1, n + 1):
        values.append(-sum(comb(k + 1, j) * b for j, b in enumerate(values)) / (k + 1))
    return values


def moments(m, max_degree, bernoulli):
    return [
        sum(comb(n+1, j) * bernoulli[j] * m**(n+1-j) for j in range(n+2)) / (n+1)
        for n in range(max_degree+1)
    ]


def check_moving_endpoint():
    max_degree = 24
    numbers = bernoulli_numbers(max_degree+1)
    at_one = moments(Q(1), max_degree, numbers)
    for m in [Q(-5, 2), Q(0), Q(1, 2), Q(7, 3), Q(11)]:
        at_m = moments(m, max_degree, numbers)
        for n in range(max_degree+1):
            reflected = sum(comb(n, j) * (-1)**j * m**(n-j) * at_m[j] for j in range(n+1))
            assert reflected == m**(n+1)/(n+1) - at_one[n]

    for d in range(1, 13):
        h = Q(d+1, 2)
        at_h = moments(h, 2*d, numbers)
        p = [Q(1)]
        for j in range(d):
            root = 1 - h + j
            p = [u - root * v for u, v in zip([0] + p, p + [0])]
        assert sum(a*b*at_h[i+j] for i, a in enumerate(p) for j, b in enumerate(p)) == 0
        power = 1 if d % 2 == 0 else 0
        assert sum(a*at_h[i+power] for i, a in enumerate(p)) != 0


if __name__ == "__main__":
    check_bounds()
    check_moving_endpoint()
    print("All rational bounds and sampled moment identities passed.")
