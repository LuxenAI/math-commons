"""Integer certificate for N/M at 53 and 59. Run python3 -IB quotient.py."""

from math import prod

# Each tuple describes |a+b*t|^weight.
FACTORS = ((0, 1, 141), (1, -7, 26), (1, -8, 5), (1, -9, 5), (4, -27, 1))
DEGREE = sum(weight for _, _, weight in FACTORS)
CELLS = 50_000
DEN = 27*CELLS


def upper_numerator():
    """All intervals [4k/DEN,4(k+1)/DEN] have the same denominator."""
    def bound(k):
        return prod(max(abs(a*DEN+4*b*k), abs(a*DEN+4*b*(k+1)))**weight
                    for a, b, weight in FACTORS)

    return max(bound(k) for k in range(CELLS))


def minimum(p, upper):
    """One plus the largest integer contradicted by the rational upper bound."""
    m = (p-1)//2
    left = upper**m
    right = p**(2*FACTORS[-1][2])*DEN**(m*DEGREE)
    lo, hi = 0, 1
    while hi**(3*DEGREE)*left < right:
        hi *= 2
    while hi-lo > 1:
        middle = (lo+hi)//2
        if middle**(3*DEGREE)*left < right:
            lo = middle
        else:
            hi = middle
    return hi


if __name__ == "__main__":
    upper = upper_numerator()
    for prime, expected in ((53, 86_947_452), (59, 715_738_290)):
        value = minimum(prime, upper)
        if value != expected:
            raise ArithmeticError("spectral quotient replay changed")
        print(prime, value)
