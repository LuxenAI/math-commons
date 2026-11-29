"""Exact determinant valuation checks for signed integer parameters."""
from collections import Counter
from fractions import Fraction
from math import comb


def multiples_of_two(n):
    n = abs(n)
    if not n:
        raise ValueError("zero has no finite valuation")
    return (n & -n).bit_length() - 1


def residue_bounds(a, b):
    total, modulus = 0, 2
    while a and modulus <= max(a)-min(b):
        left = Counter(x % modulus for x in a)
        right = Counter(x % modulus for x in b)
        total += sum(min(count,right[r]) for r,count in left.items())
        modulus *= 2
    return total


def predicted(d):
    n, odd = divmod(d+1,2)
    a = range(odd, n+odd)
    b = range(-n,0)
    return -4*n - 2*residue_bounds(a,b) - odd


def moments(m, d):
    bernoulli = [Fraction(1)]
    for n in range(1,2*d+2):
        bernoulli.append(-sum(comb(n+1,k)*b for k,b in enumerate(bernoulli))/(n+1))
    return [bernoulli[n+1]/(n+1) + sum(x**n for x in range(m))
            - sum(x**n for x in range(m,0)) for n in range(2*d+1)]


def check():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    bound = 22
    for m in (-11,-4,-1,0,1,2,5,13,22,31):
        mu = moments(m,bound)
        matrix = [[mu[i+j] for j in range(bound+1)] for i in range(bound+1)]
        determinant = Fraction(1)
        for k in range(bound+1):
            pivot = matrix[k][k]
            assert pivot
            determinant *= pivot
            assert multiples_of_two(determinant.numerator) - multiples_of_two(determinant.denominator) == predicted(k)
            for i in range(k+1,bound+1):
                factor = matrix[i][k] / pivot
                for j in range(k+1,bound+1):
                    matrix[i][j] -= factor*matrix[k][j]
    print("230 leading determinants match the predicted 2-adic valuation at 10 signed integer endpoints.")


if __name__ == "__main__":
    check()
