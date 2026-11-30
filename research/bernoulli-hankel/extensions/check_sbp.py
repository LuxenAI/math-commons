"""Construct and verify a tenth-order half-line SBP derivative in exact arithmetic.

Run with Python 3 and SymPy 1.14. Pass --coefficients to emit the dimensionless
10 by 10 norm block and all 10 by 15 boundary derivative coefficients as JSON.
"""

import argparse
import json
from math import ceil, comb, factorial

from sympy import Matrix, Rational, diag, eye, zeros


def gram_solution(moment):
    """Solve S[i-1,j] + S[i,j-1] = moment[i,j] in symmetric matrices."""
    size = moment.rows
    gram = zeros(size)
    for total in range(2 * size - 1):
        if total < size - 1:
            # The left edge fixes the first entry on this anti-diagonal.
            gram[0, total] = moment[0, total + 1]
            for i in range(1, total + 1):
                j = total - i
                gram[i, j] = moment[i, j + 1] - gram[i - 1, j + 1]
        else:
            # At even total the central entry is free. Initially choose zero.
            middle = total // 2
            if total % 2:
                gram[middle, middle + 1] = moment[middle + 1, middle + 1] / 2
            for i in range(middle + 1, size):
                j = total - i
                gram[i, j] = moment[i, j + 1] - gram[i - 1, j + 1]
                gram[j, i] = gram[i, j]
    assert gram == gram.T
    return gram


def construct():
    s = 5
    r = 2 * s
    # Outer columns begin at grid point r. C is the upper-right block of Q=KD.
    def centered(k):
        if not 1 <= k <= s:
            return 0
        return Rational((-1) ** (k + 1) * comb(2 * s, s - k), k * comb(2 * s, s))

    cross = Matrix(r, s, lambda i, j: centered(r + j - i))
    basis = Matrix(r, r, lambda i, j: Rational(i ** j, factorial(j)))
    outside = Matrix(s, r, lambda i, j: Rational((r + i) ** j, factorial(j)))
    shift = Matrix(r, r, lambda i, j: int(j == i + 1))
    endpoint = zeros(r)
    endpoint[0, 0] = 1
    flux = basis.T * cross * outside
    moment = flux + flux.T - basis.T * endpoint * basis
    gram = gram_solution(moment)

    # Choose integer diagonals above each Schur threshold to keep fractions
    # short. The alternating correction preserves both the equation and the
    # earlier leading principal blocks.
    for j in range(s, r):
        column = gram[:j, j]
        threshold = (column.T * gram[:j, :j].inv() * column)[0]
        correction = ceil(2 * threshold) + 1 - gram[j, j]
        for i in range(2 * j - r + 1, r):
            gram[i, 2 * j - i] += (-1 if (i - j) % 2 else 1) * correction
    assert gram * shift + shift.T * gram == moment

    inverse = basis.inv()
    norm = inverse.T * gram * inverse
    boundary = (basis * shift - norm.inv() * cross * outside) * inverse
    return norm, boundary.row_join(norm.inv() * cross)


def verify(norm, derivative):
    """Use ordinary monomials and the tenth-order centered stencil directly."""
    r = 10
    width = derivative.cols
    assert norm == norm.T and norm.shape == (r, r) and derivative.shape == (r, 15)
    # Independent Sylvester check in coordinates of the original grid values.
    assert all(norm[:k, :k].det() > 0 for k in range(1, r + 1))
    gram = diag(norm, eye(width - r))
    full = derivative.col_join(zeros(width - r, width))
    stencil = [Rational(v, 2520) for v in (2100, -600, 150, -25, 2)]
    for i in range(r, width):
        for k, alpha in enumerate(stencil, 1):
            full[i, i - k] = -alpha
            if i + k < width:
                full[i, i + k] = alpha
    # Omitted interior-to-interior entries continue the same skew stencil.
    flux = gram * full
    endpoint = zeros(width)
    endpoint[0, 0] = 1
    assert flux + flux.T == -endpoint
    for j in range(r + 1):
        values = Matrix([i ** j for i in range(width)])
        expected = Matrix([j * i ** (j - 1) if j else 0 for i in range(r)])
        assert (derivative * values == expected) == (j < r)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coefficients", action="store_true")
    args = parser.parse_args()
    norm, derivative = construct()
    verify(norm, derivative)
    if args.coefficients:
        matrices = {"H": norm, "D_boundary": derivative}
        print(json.dumps({
            key: [[str(x) for x in row] for row in matrix.tolist()]
            for key, matrix in matrices.items()
        }))
    else:
        print("s=5: exact 10-row SBP closure, positive-definite norm, boundary order 9.")
        print("SBP identity exact; degrees 0 through 9 differentiate exactly; degree 10 fails.")
