"""Independent rational tests of the two-mode estimate and reflected moments."""
from fractions import Fraction as Q
from math import comb, factorial, prod


def continued_moments(length, max_degree):
    # Express powers in falling factorials and take their discrete primitives.
    stirling = [1]
    values = []
    for n in range(max_degree + 1):
        values.append(sum(stirling[k] * prod((length-j for j in range(k+1)), start=Q(1)) / (k+1)
                          for k in range(n+1)))
        stirling = [0] + [stirling[k-1] + k*stirling[k] for k in range(1,n+1)] + [1]
    return values


def orthogonal(moments, size):
    def pair(p, q):
        return sum(a*b*moments[i+j] for i,a in enumerate(p) for j,b in enumerate(q))
    result = []
    for k in range(size):
        p = [Q(0)] * k + [Q(1)]
        for q,norm in result:
            coeff = pair(p, q) / norm
            for i,a in enumerate(q):
                p[i] -= coeff*a
        result.append((p, pair(p, p)))
    return result


def bernoulli_values(x, nmax):
    # Series division e^(xz) by ((e^z)-1)/z in factorial-normalized coefficients.
    coefficients = []
    for n in range(nmax+1):
        coefficients.append(x**n/factorial(n)
                            - sum(coefficients[j]/factorial(n-j+1) for j in range(n)))
    return [c*factorial(i) for i,c in enumerate(coefficients)]


def positive_weight_integrals(d):
    # Write each 1-u/j as (1-u) + ((j-1)/j)u; integrate the products by beta integrals.
    coefficients = [Q(1)]
    for j in range(1,2*d):
        update = [Q(0)]*(len(coefficients)+1)
        for k,c in enumerate(coefficients):
            update[k] += c
            update[k+1] += c*Q(j-1,j)
        coefficients = update
    s = len(coefficients)-1
    return [sum(c*factorial(k+t)*factorial(s-k)/factorial(s+t+1)
                for k,c in enumerate(coefficients)) for t in range(3)]


for d in range(1,9):
    for u in [Q(1,101), Q(2,7), Q(5,8), Q(100,101)]:
        n = d-u
        orth = orthogonal(continued_moments(n,2*d),d+1)
        for k,(p,h) in enumerate(orth):
            formula = Q(factorial(k)**4,factorial(2*k)*factorial(2*k+1))
            assert h == formula*prod(n-j for j in range(-k,k+1))
            if k:
                assert p[-2] == -k*(n-1)/2
        assert orth[-1][1] < 0 and all(h>0 for p,h in orth[:-1])
        assert orth[-1][1]/orth[-2][1] == -d*d*u*(2*d-u)/(4*(4*d*d-1))
print("Orthogonal polynomial coefficients and norms match on 32 fractional grids in degrees 1..8.")

r_prev = None
for d in range(3,31):
    mass, first, second = positive_weight_integrals(d)
    variance = second-first**2/mass
    gap = (variance - (2*d*first-second)/(4*d*d-1))/mass
    assert gap > 0
    if d == 3:
        assert (mass,first,second)==(Q(95,288),Q(863,10080),Q(731,20160))
        assert gap == Q(13331,11055625)
    if d == 4:
        assert variance/first == Q(6078022543,37483093410)
    ratio = (2*d-1)*variance/first
    if r_prev is not None:
        assert ratio >= r_prev and ratio > 1
    r_prev = ratio
print("Beta integrals verify both rational bases and the positive margin in degrees 3..30.")

for d in range(10):
    bn_one = bernoulli_values(Q(1),2*d+1)
    for m in [Q(d), Q(d)+Q(1,7), Q(d)+1]:
        values = bernoulli_values(m,2*d+1)
        moments = [values[i+1]/(i+1) for i in range(2*d+1)]
        for n in range(2*d+1):
            reflected = sum(comb(n,i)*m**(n-i)*(-1)**i*moments[i] for i in range(n+1))
            assert reflected == (m**(n+1)-bn_one[n+1])/(n+1)
        norms = [h for _,h in orthogonal(moments,d+1)]
        if m == d and d < 3:
            assert prod(norms)==[Q(-1,2),Q(-1,144),Q(-1,9600)][d]
        if d >= 3 or m >= d+1:
            assert all(h>0 for h in norms)
print("Reflected moments and required diagonal and shifted signs match at 30 parameters.")
