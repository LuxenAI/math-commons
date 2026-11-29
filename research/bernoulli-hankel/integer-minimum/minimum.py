"""Compute the exact integer positivity threshold of the Bernoulli Hankel form.

Default: obtain the signs of the graded polynomial's coefficients by one
elimination of the suffix blocks. --polynomial also constructs the integer
polynomial itself. Its coefficients can be very large even in moderate degree.
"""

import argparse
from fractions import Fraction
from math import comb, gcd
import sys


def moment_data(degree):
    n = degree + 1
    numbers = [Fraction(1)]
    for k in range(1, 2*n):
        numbers.append(-sum(comb(k+1, j)*b for j, b in enumerate(numbers))/(k+1))
    moments = [numbers[k+1]/(k+1) + sum(x**k for x in range(n))
               for k in range(2*n-1)]
    denominator = 1
    for value in moments:
        denominator = denominator*value.denominator // gcd(denominator, value.denominator)
    matrix = [[int(denominator*moments[i+j]) for j in range(n)] for i in range(n)]
    samples = [[x**k for x in range(n)] for k in range(n)]
    return denominator, matrix, samples


def exact_div(a, b):
    quotient, remainder = divmod(a, b)
    if remainder:
        raise ArithmeticError("A fraction-free elimination division was not exact.")
    return quotient


def adjugate_action(matrix, rhs):
    """Return det(matrix) and adj(matrix) times rhs for positive definite matrix."""
    n = len(matrix)
    rows = [left[:] + right[:] for left, right in zip(matrix, rhs)]
    previous = 1
    for k in range(n-1):
        pivot = rows[k][k]
        if pivot <= 0:
            raise ArithmeticError("The reference Gram matrix is not positive definite.")
        for i in range(k+1, n):
            factor = rows[i][k]
            for j in range(k+1, 2*n):
                rows[i][j] = exact_div(pivot*rows[i][j] - factor*rows[k][j], previous)
        previous = pivot
    determinant = rows[-1][n-1]
    if determinant <= 0:
        raise ArithmeticError("The reference Gram determinant is not positive.")
    solution = [[0]*n for _ in range(n)]
    for i in reversed(range(n)):
        for j in range(n):
            residual = determinant*rows[i][n+j] - sum(
                rows[i][h]*solution[h][j] for h in range(i+1, n))
            solution[i][j] = exact_div(residual, rows[i][i])
    return determinant, solution


def update_matrix(degree):
    """Return the least positive denominator q and integer C=q(I−V^T H_n^−1 V)."""
    if degree < 0:
        raise ValueError("degree must be nonnegative")
    n = degree + 1
    scale, matrix, samples = moment_data(degree)
    denominator, adj_times_samples = adjugate_action(matrix, samples)
    numerator = [[0]*n for _ in range(n)]
    divisor = denominator
    for i in range(n):
        for j in range(i, n):
            entry = (denominator if i == j else 0) - scale*sum(
                samples[h][i]*adj_times_samples[h][j] for h in range(n))
            numerator[i][j] = numerator[j][i] = entry
            divisor = gcd(divisor, entry)
    return denominator//divisor, [[x//divisor for x in row] for row in numerator]


def reverse_pivots(matrix):
    """Yield the index and sign of each reverse pivot, stopping on demand."""
    n = len(matrix)
    remaining = [row[::-1] for row in reversed(matrix)]
    for m in reversed(range(n)):
        pivot = remaining[0][0]
        if not pivot:
            raise ArithmeticError("Unexpected singular integer-parameter Gram matrix.")
        direction = 1 if pivot > 0 else -1
        yield m, direction
        # Multiply the next Schur complement by |pivot|, a positive scalar.
        # Remove common integer factors to keep the following pivots small.
        reduced = [[direction*(pivot*remaining[i][j] - remaining[i][0]*remaining[0][j])
                    for j in range(1, m+1)] for i in range(1, m+1)]
        divisor = 0
        for row in reduced:
            for value in row:
                divisor = gcd(divisor, value)
        if reduced and not divisor:
            raise ArithmeticError("Unexpected zero Schur complement.")
        remaining = [[value//divisor for value in row] for row in reduced]


def suffix_signs(matrix):
    """Return all suffix determinant signs, including the empty determinant."""
    signs = [1]*(len(matrix)+1)
    for index, direction in reverse_pivots(matrix):
        signs[index] = signs[index+1] * direction
    return signs


def minimum_from_signs(signs):
    return 1 + max(k for k, value in enumerate(signs) if value < 0)


def minimum(degree):
    matrix = update_matrix(degree)[1]
    return first_failure(matrix)


def first_failure(matrix):
    for index, direction in reverse_pivots(matrix):
        if direction < 0:
            return index + 1
    raise ArithmeticError("Expected a failing integer at or above zero.")


def characteristic_plus(matrix):
    """Coefficients of det(zI+matrix), low to high, by integral bordering."""
    n = len(matrix)
    descending = [1]
    for i in reversed(range(n)):
        tail = range(i+1,n)
        toeplitz = [1, matrix[i][i]]
        vector = [matrix[j][i] for j in tail]
        for k in range(len(vector)):
            moment = sum(matrix[i][j]*x for j,x in zip(tail, vector))
            toeplitz.append((-1 if k % 2 == 0 else 1)*moment)
            if k+1 < len(vector):
                vector = [sum(matrix[j][h]*x for h,x in zip(tail, vector)) for j in tail]
        descending = [sum(toeplitz[k-h]*descending[h]
                          for h in range(min(k, len(descending)-1)+1))
                      for k in range(len(descending)+1)]
    return descending[::-1]


def graded_polynomial(matrix):
    n = len(matrix)
    bound = max(2, max(sum(abs(entry) for entry in row) for row in matrix))
    base = 1 + (2*bound)**n
    weighted = [[base**j * v for v in row] for j,row in enumerate(matrix)]
    return base, characteristic_plus(weighted)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("degree", type=int)
    parser.add_argument("--polynomial", action="store_true",
                        help="also print the base and coefficients in ascending degree")
    args = parser.parse_args()
    if args.degree < 0:
        parser.error("degree must be nonnegative")
    scale, matrix = update_matrix(args.degree)
    result = first_failure(matrix)
    print(f"m*({args.degree}) = {result}")
    if args.polynomial:
        base, coefficients = graded_polynomial(matrix)
        if [1 if x > 0 else -1 if x < 0 else 0 for x in coefficients] != suffix_signs(matrix):
            raise ArithmeticError("Polynomial and suffix signs disagree.")
        if hasattr(sys, "set_int_max_str_digits"):
            sys.set_int_max_str_digits(0)
        print(f"q = {scale}\nbase = {base}\ncoefficients (low to high) = {coefficients}")


if __name__ == "__main__":
    main()
