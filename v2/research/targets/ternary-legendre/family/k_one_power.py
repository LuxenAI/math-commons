"""Exact numerical checks for k-one-power.md. No word or parameter search."""

from fractions import Fraction as F
from math import prod


def require(condition, label):
    if not condition:
        raise ArithmeticError(label)


def density(tail, r_bound, a_bound):
    """Use the upper bound on 1/s + 1/t + 1/u in (2) and (3)."""
    require(F(1, 34) - tail > F(2, 70), "q < 70")
    # The primes below 70 are at most 67. No prime lies between 31 and 37.
    for q_max, denominator in (
        (31, F(1, 35 * 31) - tail),
        (67, F(1, 34) - F(1, 37) - tail),
    ):
        require(denominator > 0, "positive reciprocal bound")
        require(1 / denominator < r_bound, f"r < {r_bound}")
        require(q_max / denominator < a_bound, f"A < {a_bound}")


def main():
    k_cap, power_cap = 10**27, 4 * 10**21
    initial_a = 3_451_000
    require(35 * power_cap > 9 * 10**22, "initial k lower bound")
    require(prod(F(n - 1, n) for n in (163, 167, 173, 179, 181)) > F(33, 34), "q <= 157")
    require(140 * 157**2 < initial_a, "initial A bound")
    require(10 * 105 * initial_a**2 < 10**22, "k > 10M")

    # Power caps for k > h and d = 8k +/- 1.
    h = 10**8
    ordinary, exceptional = F(2126, 1000), F(43, 10)
    row, col = F(53, 10), F(21001, 1000)
    require((34 + F(2, h * (8 * h - 1))) / 16 < ordinary, "L/(16p)")
    require(F(34 * (8 * h + 1), 16 * h) + F(2, 16 * h**2) < 18, "L/(16k^2)")
    require(F(34 * h, 8 * h - 1) + F(2, (8 * h - 1)**2) < exceptional, "L/d^2")
    require(F(34 * (8 * h - 1), 16 * h) > 4, "principal ordinary power")
    require(ordinary * 21 < 45, "X < 45M")
    require(ordinary * F(8, 7) < exceptional, "k < 4.3 Mst in the row case")
    require(ordinary * (F(1, 34) + F(1, 20)) < 1, "column support contradiction")
    require(F(34, 8) + F(1, 8 * 5) < exceptional, "k < 4.3 Mst in the column case")
    require(F(17, 8 * 35) + F(1, 8 * 5 * 35**2) < F(1, 2), "linear correction")
    require(ordinary * (70 + F(1, 7)) < 300 and F(34 * 70 + 1, 8) < 300, "first bound (6)")
    require(row * 70 == 371 and exceptional * 70 == 301, "two products in (6)")
    require((col * 70 + 1) / 8 < 371 and F(17 * 70 + 1, 8) < 371, "second bound (6)")

    require(301 * initial_a**2 * 6500**3 < k_cap, "step 1, k")
    require(9 * 301 * initial_a * 6500**3 < power_cap, "step 1, R")
    density(F(3, 6500), 2174, 68000)
    require(68000 * power_cap < 9 * k_cap, "common lower bound for k")
    require(9 * 301 * 68000 * 27800**3 < power_cap, "s > 27800")
    density(F(3, 27800), 1230, 39000)
    require(9 * 301 * 39000 * 33000**3 < power_cap and 105 * 39000 < 4100000, "step 3")
    require(9 * row * 1230 * 4100000**2 < power_cap, "exclude (4)")

    def lower_t(s_bound):
        return power_cap / (9 * exceptional * s_bound**2)

    require(lower_t(4100000) > 6000000, "t > 6000000")
    density(F(1, 33000) + F(2, 6000000), 1124, 35000)
    require(105 * 35000 == 3675000, "first upper bound on s")
    for old, new in ((3675000, 1810000), (1810000, 1340000)):
        require(F(1, 35 * 35000) - 2 / lower_t(old) > F(1, new), f"s < {new}")

    m = 47 * 10**9
    require(35000 * 1340000 < m, "final M")
    require(9 * 1124 * 1340000 * 70 * m < power_cap * 35, "same side")
    require(300 * 1124 * m**2 < k_cap and 371 * 35000**2 * m < k_cap, "opposite sides")
    require(70 * m < power_cap, "R cannot share the side of t")
    require(2401 * 2969**2 * m**5 < power_cap**3, "cube bound on R")
    require(77 * 5**37 < 8 * k_cap < 77 * 5**38, "base 5 using only k and the two cofactors")
    for base, cofactor, exponent in ((5, 77, 30), (7, 55, 25), (11, 35, 20)):
        require(power_cap * cofactor < 8 * k_cap, "cofactor comparison")
        require(base**exponent < power_cap < base ** (exponent + 1), f"power of {base}")
    print("All rational checks passed. k < 10^27, R < 4*10^21, exponent caps 30/25/20.")


if __name__ == "__main__":
    main()
