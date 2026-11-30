"""Check the exact SBP width obstruction using Python 3 and SymPy 1.14."""

from fractions import Fraction as Q
from math import comb, factorial

from sympy import Matrix


def binomial_polynomial(n):
    """Coefficients of x(x-1)...(x-n+1)/n!, in ascending powers."""
    coeffs = [1]
    for k in range(n):
        product = [0] * (len(coeffs) + 1)
        for j, coeff in enumerate(coeffs):
            product[j] -= k * coeff
            product[j + 1] += coeff
        coeffs = product
    return [Q(coeff, factorial(n)) for coeff in coeffs]


def first_row_obstruction(s):
    n = 2 * s
    r = n - 1
    weights = [Q((-1) ** (h + 1) * comb(n, s - h), h * comb(n, s))
               for h in range(1, s + 1)]

    def moment(i, j):
        value = sum(alpha * (k ** i * (k + h) ** j + (k + h) ** i * k ** j)
                    for h, alpha in enumerate(weights, 1) for k in range(r - h, r))
        return value / (factorial(i) * factorial(j)) - int(i == j == 0)

    row = [moment(0, j + 1) for j in range(r)]
    last = sum((-1) ** (i - 1) * moment(i, n - i) for i in range(1, n)) / 2
    row.append(last)
    ordinary = binomial_polynomial(r)
    # Convert the falling factorial to the x**j/j! basis.
    return sum(value * factorial(j) * ordinary[j] for j, value in enumerate(row))


def integral_obstruction(s):
    n = 2 * s
    integral = sum(c / (j + 1) for j, c in enumerate(binomial_polynomial(n)))
    correction = Q(n - 1, 2 * (n + 1) * comb(n, s))
    return -integral + (-1) ** s * correction


def uncompressed_ranks():
    """Assemble the original width-nine stencil equations, without the Gram map."""
    r = 9
    # Frozen tenth-order first-derivative coefficients on a unit grid.
    alpha = [Q(v, 2520) for v in (2100, -600, 150, -25, 2)]
    skew = {(i, k): j for j, (i, k) in
            enumerate((i, k) for i in range(r) for k in range(i + 1, r))}
    symmetric = {(i, k): len(skew) + j for j, (i, k) in
                 enumerate((i, k) for i in range(r) for k in range(i, r))}
    equations = []
    for i in range(r):
        for degree in range(10):
            row = [0] * (len(skew) + len(symmetric))
            for k in range(r):
                if k < i:
                    row[skew[k, i]] -= k ** degree
                if k > i:
                    row[skew[i, k]] += k ** degree
                if degree:
                    pair = (min(i, k), max(i, k))
                    row[symmetric[pair]] -= degree * k ** (degree - 1)
            # A V - H V' = e0 e0.T V/2 - C W in ordinary monomials.
            rhs = Q(int(i == degree == 0), 2)
            rhs -= sum(weight * (i + h) ** degree for h, weight in
                       enumerate(alpha, 1) if i + h >= r)
            equations.append(row + [rhs])
    augmented = Matrix(equations)
    return augmented[:, :-1].to_DM().rank(), augmented.to_DM().rank()


if __name__ == "__main__":
    for s in range(1, 13):
        value = first_row_obstruction(s)
        assert value == integral_obstruction(s)
        assert (value == 0) == (s == 1)
        assert (value < 0) == (s == 3)
        print(f"s={s:2d}  U_s={value}")
    assert first_row_obstruction(5) == Q(224803, 43545600)
    rank, augmented_rank = uncompressed_ranks()
    assert augmented_rank > rank
    print(f"s=5, width 9: exact ranks {rank} and {augmented_rank}; inconsistent.")
