"""Exact arithmetic checks for the integer-parameter nonsingularity theorem."""
from fractions import Fraction as Q
from itertools import permutations
from math import comb


def valuation(x):
    p, q = x.as_integer_ratio()
    if not p:
        return float('inf')
    return (p & -p).bit_length() - (q & -q).bit_length()


def suffix_permutation(n, shift):
    if not n:
        return ()
    largest = 1 << ((2*n-2+shift).bit_length()-1)
    remaining = largest-shift-n+1
    return suffix_permutation(remaining, shift) + tuple(
        largest-shift-i for i in range(remaining, n)
    )


def check_matchings():
    for n in range(1, 8):
        for shift in (1, 2):
            def score(p):
                return sum(valuation(i+j+shift) for i, j in enumerate(p))
            preferred = suffix_permutation(n, shift)
            top = score(preferred)
            for p in permutations(range(n)):
                assert p == preferred or score(p) < top
        top = sum(valuation(i+j+2) for i, j in enumerate(suffix_permutation(n, 2)))
        for removed in range(1, n+1):
            rows = [i for i in range(n+1) if i != removed]
            for p in permutations(range(n)):
                assert sum(valuation(i+j+1) for i,j in zip(rows,p)) <= top


def inverse_and_det(matrix):
    n = len(matrix)
    augmented = [row[:] + [Q(i == j) for j in range(n)] for i,row in enumerate(matrix)]
    result = Q(1)
    for i in range(n):
        pivot = next(k for k in range(i,n) if augmented[k][i])
        if pivot != i:
            augmented[i], augmented[pivot] = augmented[pivot], augmented[i]
            result = -result
        value = augmented[i][i]
        result *= value
        augmented[i] = [v/value for v in augmented[i]]
        for j in range(n):
            if j != i:
                scale = augmented[j][i]
                augmented[j] = [a-scale*b for a,b in zip(augmented[j], augmented[i])]
    return [row[n:] for row in augmented], result


def check_matrices():
    bernoulli = [Q(1)]
    for n in range(1, 35):
        bernoulli.append(-sum(comb(n+1,j)*b for j,b in enumerate(bernoulli))/(n+1))
    for d in range(17):
        base = [[bernoulli[i+j+1]/(i+j+1) for i in range(d+1)] for j in range(d+1)]
        inverse, determinant = inverse_and_det(base)
        assert all(valuation(x) >= 1 for row in inverse for x in row)
        for m in (-7,-1,1,2,3,7,17):
            delta = [sum(k**j for k in range(m)) if m>=0 else
                     -sum(k**j for k in range(m,0)) for j in range(2*d+1)]
            shifted = [[b+delta[i+j] for j,b in enumerate(row)] for i,row in enumerate(base)]
            _, det_shifted = inverse_and_det(shifted)
            assert valuation(det_shifted) == valuation(determinant)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    check_matchings()
    print("Square matching uniqueness and all row replacements verified at sizes 1 through 7.")
    check_matrices()
    print("Even inverses and constant determinant valuations verified for d=0..16 at seven nonzero integer parameters.")
