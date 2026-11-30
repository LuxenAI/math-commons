"""Exact checks for the variable-height conjugate pairs in finite-lower.md."""
from fractions import Fraction as F
from pathlib import Path
import sys

# Reuse the rational polynomial and interval-certificate routines from the
# limiting proof. Isolated Python mode still allows this explicit local import.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "limiting-ratio"))
from lower_check import (  # noqa: E402
    bernoulli_at, difference, multiply, positive_on_interval, translate,
)


def value(poly, x):
    result = 0
    for coefficient in reversed(poly):
        result = result * x + coefficient
    return result


def kernel(t, s, eta2):
    return (t - s) / ((t - s)**2 + 4 * eta2 * s)


def check_field_derivative():
    # Parametrize the square root r by rational values. The derivative of G
    # depends on h=1/c but is independent of the additive log constant.
    c = F(3, 5)
    A = 1 - c*c
    for r in [F(2, 3), F(3, 4), F(5, 4), F(2)]:
        z = A / (1 - r*r)
        dr = A / (2*z*z*r)
        dG = (-2/c + 1/(r+c) - 1/(r-c)) * dr
        dF = dG - (1/z - 1/(z-1))
        assert dF == -A / (c*z*z*(r+c))


def check_kernel():
    for eta2 in [F(1, 25), F(1, 49)]:
        for t in [4*eta2, F(1, 2), F(9, 10)]:
            center = t - 2*eta2
            height2 = 4*eta2*(t - eta2)
            for s in [F(0), t/4, t, F(3, 4), F(1)]:
                denominator = (center-s)**2 + height2
                real_part = (center-s)/denominator
                correction = 2*eta2/denominator
                assert kernel(t, s, eta2) == real_part + correction
                assert correction > 0


def check_witness():
    m, k = 24, 4
    N = m + 1
    eta2 = F(1, N)
    nodes = [F(1, N), F(3, N)]
    pairs = [1]
    for s in nodes:
        center = N*s
        height2 = 4*N*N*eta2*s
        pairs = multiply(pairs, [center*center + height2, -2*center, 1])
    derivative = [i * pairs[i] for i in range(1, len(pairs))]
    for i in range(1, 2*N):
        t = F(i, 2*N)
        exact_field = F(2, N) * sum(kernel(t, s, eta2) for s in nodes)
        assert value(derivative, N*t) == value(pairs, N*t) * exact_field

    factor = [0]*(2*k + 1) + multiply(pairs, pairs)
    grid = [1]
    for j in range(m):
        grid = multiply(grid, [-j, 1])
    grid2 = multiply(grid, grid)
    end2 = [m*m, -2*m, 1]
    primitive = multiply(multiply(grid2, end2), factor)
    bracket = difference(multiply([1, 2, 1], translate(factor, 1)),
                         multiply(end2, factor))
    square_sum = difference(translate(primitive, 1), primitive)
    assert multiply(grid2, bracket) == square_sum
    assert all(positive_on_interval(bracket, j, j + 1) for j in range(m))
    # Exterior signs follow from the positive real centers, as in finite-lower.md.
    moments = bernoulli_at(m, len(square_sum))
    direct = sum(a*moments[i+1]/(i+1) for i, a in enumerate(square_sum))
    integral = sum(F(a, i+1) for i, a in enumerate(primitive))
    assert value(primitive, m) == 0
    assert direct == -integral < 0
    assert len(primitive) - 1 == 2*(N + k + 2*len(nodes)) + 1


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    check_field_derivative()
    check_kernel()
    check_witness()
    print("Field derivative and variable-height kernel identities passed.")
    print("m=24 witness passed all 24 interval certificates and exact Bernoulli evaluation.")
