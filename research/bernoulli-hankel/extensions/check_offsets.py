"""Exact replay for the Bernoulli moment matrices with averaged grid offsets."""

from fractions import Fraction as F
from math import comb, prod


def bernoulli_numbers(limit):
    values = [F(1)]
    for n in range(1, limit + 1):
        values.append(-sum(comb(n + 1, k) * b for k, b in enumerate(values)) / (n + 1))
    return values


def moment_sequence(m, limit, offsets, numbers):
    """offsets(k) is the kth raw moment of the offset probability."""
    result = []
    for k in range(limit + 1):
        n = k + 1
        result.append(sum(
            comb(n, j) * numbers[n - j] * (m**j - offsets(j))
            for j in range(n + 1)
        ) / n)
    return result


def pairing(p, q, moments):
    return sum(a * b * moments[i + j] for i, a in enumerate(p) for j, b in enumerate(q))


def strict_hankel_positivity(moments):
    dimension = (len(moments) + 1) // 2
    matrix = [[moments[i + j] for j in range(dimension)] for i in range(dimension)]
    for k in range(dimension):
        pivot = matrix[k][k]
        if pivot <= 0:
            return False
        for i in range(k + 1, dimension):
            multiplier = matrix[i][k] / pivot
            for j in range(k + 1, dimension):
                matrix[i][j] -= multiplier * matrix[k][j]
    return True


def check_primitive(numbers):
    for offset in (lambda k: F(1, 2)**k,
                   lambda k: F(1, k + 1),
                   lambda k: F(6, (k + 2) * (k + 3))):
        for m in (F(-3, 5), F(0), F(1), F(9, 2)):
            moments = moment_sequence(m, 14, offset, numbers)
            shifted = moment_sequence(m + 1, 14, offset, numbers)
            for n in range(1, 16):
                difference = sum(comb(n, j) * moments[j] for j in range(n))
                assert difference == m**n - offset(n)
            assert all(b - a == m**k for k, (a, b) in enumerate(zip(moments, shifted)))


def check_witnesses(max_degree, numbers):
    for d in range(1, max_degree + 1):
        length = d - F(1, 2)
        point = moment_sequence(d, 2 * d, lambda k: F(1, 2)**k, numbers)
        uniform = moment_sequence(d, 2 * d, lambda k: F(1, k + 1), numbers)
        previous, current = [], [F(1)]
        for j in range(d + 1):
            norm = length * prod(length**2 - i**2 for i in range(1, j + 1))
            norm /= (2 * j + 1) * comb(2 * j, j)**2
            assert pairing(current, current, point) == norm
            assert (norm < 0) == (j == d)
            assert all(sum(a * point[i + k] for i, a in enumerate(current)) == 0
                       for k in range(j))
            if j == d:
                weight = F(1, 50000**d)
                assert (1 - weight) * norm + weight * pairing(current, current, uniform) < 0
                break
            beta = F(0) if j == 0 else j**2 * (length**2 - j**2) / (4 * (4 * j**2 - 1))
            following = [F(0)] + current
            for i, a in enumerate(current):
                following[i] -= length * a / 2
            for i, b in enumerate(previous):
                following[i] -= beta * b
            previous, current = current, following


def check_thresholds(numbers):
    for d in range(9):
        for t in (F(0), F(1, 5), F(1, 2), F(4, 5), F(1)):
            first = d + 1 + int(t == 1)
            for m in (first - 1, first):
                moments = moment_sequence(m, 2 * d, lambda k: t**k, numbers)
                assert strict_hankel_positivity(moments) == (m == first)
        beta_offset = lambda k: F(6, (k + 2) * (k + 3))
        assert strict_hankel_positivity(moment_sequence(d + 1, 2 * d, beta_offset, numbers))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    max_degree = 16
    bernoulli = bernoulli_numbers(2 * max_degree + 1)
    check_primitive(bernoulli)
    print("Discrete primitive and unit-step identities hold for three offset laws.")
    check_thresholds(bernoulli)
    print("First passing integers matched for five point masses in degrees 0 through 8.")
    check_witnesses(max_degree, bernoulli)
    print(f"Exact Gram norms, orthogonality and negative mixture witnesses through degree {max_degree}.")
