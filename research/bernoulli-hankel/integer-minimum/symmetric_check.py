"""Exact constants and a rational test of the signed junction used in the lower bound."""
from fractions import Fraction as F
from math import comb, factorial


def multiply(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def bernoulli_numbers(n):
    numbers = [F(1)]
    for k in range(1, n+1):
        numbers.append(-sum(comb(k+1, i)*c for i, c in enumerate(numbers))/(k+1))
    return numbers


def bernoulli_at(numbers, n, x):
    return sum(comb(n, j)*numbers[j]*x**(n-j) for j in range(n+1))


def check_junction():
    # b=k-1/2, right nodes 3,4,5. E(x) has roots at ±3/2 and ±5/2.
    # x denotes displacement from b. P(b+x)=(1+x)E(x).
    k, m = 3, 6
    b = F(2*k-1, 2)
    E = multiply([-F(9,4), F(0), F(1)], [-F(25,4), F(0), F(1)])
    p = multiply([F(1), F(1)], E)
    q = multiply(p, p)
    numbers = bernoulli_numbers(len(q))
    # Direct L_m((x-b)^n) by translation from ordinary Bernoulli moments.
    moment = [bernoulli_at(numbers, n+1, m)/(n+1) for n in range(len(q))]
    value = sum(a * sum(comb(n,j)*(-b)**(n-j)*moment[j] for j in range(n+1))
                for n, a in enumerate(q))
    left = -sum(a * (-b)**(n+1)/(n+1) for n, a in enumerate(q))
    samples = sum(sum(a*(j-b)**n for n,a in enumerate(q)) for j in range(k,m))
    assert sum(a*F(3,2)**n for n,a in enumerate(q)) == 0
    assert sum(a*F(5,2)**n for n,a in enumerate(q)) == 0
    # At b=k-1/2 the midpoint correction on the n-th shifted power is B_(n+1)(1/2)/(n+1).
    correction = sum(a*bernoulli_at(numbers,n+1,F(1,2))/(n+1) for n,a in enumerate(q))
    assert value == left + samples + correction
    assert correction < 0
    return correction


def cos_partial(x, last):
    return sum((-1)**k*x**(2*k)/factorial(2*k) for k in range(last+1))


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    # Rigorous brackets from the alternating cosine series near the fixed point.
    lo, hi = F(73908513,10**8), F(73908514,10**8)
    assert cos_partial(lo, 5) > lo and cos_partial(hi, 6) < hi
    assert F(6765120,10**7) < 1/(2*hi) < 1/(2*lo) < F(6765121,10**7)
    # For B=4/15 and R=2/5 the condition 2A+2B atan(B/A)<1 proves the exact subcase 2/3.
    B, R = F(4,15), F(2,5)
    assert B+R == F(2,3)
    square = R**2-B**2
    assert square < F(3,10)**2 and B**2/square < F(9,10)**2
    x = F(3,4)
    assert x-x**3/6 > F(9,10)*(1-x**2/2+x**4/24)
    assert 2*F(3,10) + 2*B*x == 1
    print("Fixed-point bound in (0.6765120,0.6765121); rational 2/3 subcase verified.")
    print("Signed junction and exterior-root cancellation verified; correction =",check_junction())


if __name__ == "__main__":
    main()
