"""Check the coefficient-field count by multiplying polynomials on the root grid.

No primitive root or signed permutation is used. For each small field, try
every assignment of nonzero coefficients against all triples of alternants.
Run python3 check_descent.py from the report directory.
"""

from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd


def signed_monomials(exponents):
    for permuted in permutations(exponents):
        inversions = sum(a > b for a, b in combinations(permuted, 2))
        yield permuted, (-1) ** inversions


def triple_products(order, rank, prime):
    basis = list(combinations(range(order), rank))
    index = {exponents: i for i, exponents in enumerate(basis)}
    polynomials = [list(signed_monomials(exponents)) for exponents in basis]
    products = {}
    for i, j, k in combinations_with_replacement(range(len(basis)), 3):
        coefficients = [0] * len(basis)
        for (a, u), (b, v), (c, w) in product(polynomials[i], polynomials[j], polynomials[k]):
            powers = tuple((x + y + z) % order for x, y, z in zip(a, b, c))
            # In an alternating polynomial, this sorted monomial has coefficient
            # equal to its alternant coefficient. All other orderings follow by sign.
            if powers in index:
                coefficients[index[powers]] += u * v * w
        products[i, j, k] = [value % prime for value in coefficients]
    return basis, products


def check(order, rank, prime):
    basis, source = triple_products(order, rank, prime)
    other_basis, target = triple_products(order, order - rank, prime)
    other_index = {exponents: i for i, exponents in enumerate(other_basis)}
    complements = [
        other_index[tuple(e for e in range(order) if e not in exponents)] for exponents in basis
    ]
    equations = []
    for (i, j, k), coefficients in source.items():
        target_triple = tuple(sorted((complements[i], complements[j], complements[k])))
        for h, left in enumerate(coefficients):
            right = target[target_triple][complements[h]]
            if left or right:
                equations.append((i, j, k, h, left, right))

    count = 0
    for factors in product(range(1, prime), repeat=len(basis)):
        if all((left * factors[h] - right * factors[i] * factors[j] * factors[k]) % prime == 0
               for i, j, k, h, left, right in equations):
            count += 1

    square = (-1) ** ((order - 1) // 2) * pow(order, 2 * rank - order, prime) % prime
    expected = 2 * gcd(order, prime - 1) if square in {a*a % prime for a in range(1, prime)} else 0
    assert count == expected, (order, rank, prime, count, expected)
    print(f"M={order} N={rank} p={prime}: {count} solutions among {(prime-1)**len(basis)} assignments")


if __name__ == "__main__":
    cases = [(3, 1, 5), (3, 2, 7), (4, 1, 3), (4, 2, 3), (4, 3, 3),
             (4, 2, 5), (5, 2, 3), (5, 3, 3), (5, 1, 19)]
    for case in cases:
        check(*case)
