"""Exact small-degree checks for the real-parameter bound at m=d."""

from fractions import Fraction
from math import comb


def weight_moments(d):
    # w(u) is a constant multiple of h_(d-1)(d-u). Keep integer coefficients.
    weight = [1]
    for j in range(1, 2*d):
        weight = [j*x-y for x, y in zip(weight+[0], [0]+weight)]
    return [sum(Fraction(c, i+k+1) for i, c in enumerate(weight))
            for k in range(3)]


def top_two_margin(d):
    mass, first, second = weight_moments(d)
    mean = first/mass
    return second/mass - mean**2 + (second/mass - 2*d*mean)/(4*d*d-1)


def bernoulli_moments(d):
    # An independent direct calculation at integer m=d via the shift identity.
    numbers = [Fraction(1)]
    for n in range(1, 2*d+2):
        numbers.append(-sum(comb(n+1, k)*numbers[k] for k in range(n))/(n+1))
    return [numbers[n+1]/(n+1) + sum(j**n for j in range(d))
            for n in range(2*d+1)]


def leading_minors(moments, d):
    matrix = [[moments[i+j] for j in range(d+1)] for i in range(d+1)]
    determinant = Fraction(1)
    for k in range(d+1):
        pivot = matrix[k][k]
        assert pivot != 0
        determinant *= pivot
        yield determinant
        for i in range(k+1, d+1):
            multiplier = matrix[i][k]/pivot
            for j in range(k+1, d+1):
                matrix[i][j] -= multiplier*matrix[k][j]


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    expected = [Fraction(-1, 2), Fraction(-1, 144), Fraction(-1, 9600)]
    for d, determinant in enumerate(expected):
        assert list(leading_minors(bernoulli_moments(d), d))[-1] == determinant
        print(f"d={d}, determinant at m=d: {determinant}")
    for d in range(3, 9):
        margin = top_two_margin(d)
        assert margin > 0
        assert all(x > 0 for x in leading_minors(bernoulli_moments(d), d))
        print(f"d={d}, two-mode margin: {margin}")
    mass, first, second = weight_moments(4)
    ratio = (second - first**2/mass)/first
    assert ratio == Fraction(6078022543, 37483093410)
    assert 7*ratio > 1
    print(f"d=4 induction base V/M: {ratio} > 1/7")


if __name__ == "__main__":
    main()
