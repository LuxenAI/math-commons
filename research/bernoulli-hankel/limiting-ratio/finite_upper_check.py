"""Exact checks for the cell crossings and the dual arcsine field."""
from fractions import Fraction as F
from math import comb, prod


def check_crossings():
    m = 10

    def primitive(x):
        pair = (x-1)**2 + 4
        return x**11 * pair**2 * prod((x-i)**2 for i in range(m+1))

    level = primitive(F(1, 2))/2
    midpoints = [primitive(F(2*i+1, 2))-level for i in range(m)]
    assert level > 0 and midpoints == sorted(midpoints)
    for j in range(m):
        assert primitive(j)-level < 0 < midpoints[j]
        assert primitive(j+1)-level < 0
    print("Two distinct sign crossings inside each of ten mesh cells.")


def check_dual_field():
    # Normalized moments of sqrt(x/(A-x)) dx / pi on (0,A), from beta recurrence.
    # The field at infinity is 1-(1-A/z)^(-1/2).
    A = F(7,19)
    moment = A/2
    for k in range(24):
        expansion = F(comb(2*k+2, k+1), 4**(k+1)) * A**(k+1)
        assert moment == expansion
        moment *= A * F(2*k+3, 2*k+4)
    print("All 24 field coefficients agree with the exact beta moments.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    check_crossings()
    check_dual_field()
