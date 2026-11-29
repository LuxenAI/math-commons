"""Rational checks for the centered correction, the constants, and the sampling test."""

from fractions import Fraction as F
from math import comb, factorial, gcd


def positive_hankel(moments, degree):
    """Sylvester's criterion via fraction-free elimination of a scaled Hankel matrix."""
    den = 1
    for moment in moments:
        den = den * moment.denominator // gcd(den, moment.denominator)
    mat = [[int(den * moments[i+j]) for j in range(degree+1)] for i in range(degree+1)]
    previous = 1
    for k in range(degree+1):
        pivot = mat[k][k]
        if pivot <= 0:
            return False
        for j in range(k+1, degree+1):
            for i in range(j, degree+1):
                num = pivot * mat[i][j] - mat[i][k] * mat[j][k]
                quotient, rem = divmod(num, previous)
                assert rem == 0
                mat[i][j] = quotient
        previous = pivot
    return True


def verify_degree(d):
    # Least odd a at least 17(d+1)/25, with b=a/2.
    a = (17*(d+1) + 24) // 25
    a += (1-a) % 2
    k = (a+1)//2
    bn = [F(1)]
    for n in range(1, 2*d+2):
        bn.append(-sum(comb(n+1,j)*x for j,x in enumerate(bn))/(n+1))
    # Use the monomial z^n with z=2(x-b). Compute R_b from the difference
    # between shifted Bernoulli moments and the integral, and check the
    # Bernoulli half-argument identity by a separate polynomial evaluation.
    plus, minus, mixed = [], [], []
    for n in range(2*d+1):
        right = F(a**(n+1), 2*(n+1))
        left = (-1)**n * right
        sample = sum((2*j-a)**n for j in range(k,d+1))
        half_bernoulli = sum(comb(n+1,j) * bj * F(1,2)**(n+1-j)
                             for j,bj in enumerate(bn[:n+2]))
        error = 2**n * half_bernoulli / (n+1)
        assert error == (1-2**n) * bn[n+1] / (n+1)
        plus.append(left + right + 3*error)
        minus.append(left + right - 3*error)
        mixed.append(2*left + 3*sample - right)
    assert positive_hankel(plus,d) and positive_hankel(minus,d)
    assert positive_hankel(mixed,d)
    print(f"d={d}, a={a}: both correction bounds and the sampling inequality pass")


def main():
    # pi > 3.14 and e^(343/100) exceeds any of its positive Taylor partial sums.
    low_pi = F(314,100)
    upper_r = F(50,17) / low_pi
    exp_lower = sum(F(343,100)**k/factorial(k) for k in range(15))
    assert exp_lower > (1+upper_r)/(1-upper_r)
    assert F(3,16)*F(343,200) + F(3,8)/(11*low_pi) < F(1,3)
    for j in range(50):
        assert (4*j+3)*(2*j+4)*(2*j+2) - (4*j+7)*(2*j+3)*(2*j+1) == 3
    for d in (12,16,20,24,28,32):
        verify_degree(d)


if __name__ == "__main__":
    main()
