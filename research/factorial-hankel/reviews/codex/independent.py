from fractions import Fraction as F
from math import comb, factorial
from hashlib import sha256


def det(rows):
    a = [r[:] for r in rows]
    previous = 1
    for k in range(len(a) - 1):
        pivot = a[k][k]
        assert pivot > 0
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                val = pivot * a[i][j] - a[i][k] * a[k][j]
                a[i][j], remainder = divmod(val, previous)
                assert remainder == 0
        previous = pivot
    return a[-1][-1] if a else 1


def schur(rows):
    return F(det(rows), det([r[1:] for r in rows[1:]]))


def peel(series):
    # If F=1/(1-c*z*G), G=(1-1/F)/(cz).
    c = series[1]
    inverse = [F(1)]
    for k in range(1, len(series)):
        inverse.append(-sum(series[j]*inverse[k-j] for j in range(1, k+1)))
    return c, [-s/c for s in inverse[1:]]


count = 18
series = [F(factorial(j)**2) for j in range(2*count+1)]
K = term = F(1)
coefficients = []
for n in range(count + 1):
    a = [[comb(i+j,i)**2 for j in range(n+1)] for i in range(n+1)]
    discrepancy = schur(a)
    if n > 0:
        odd, series = peel(series)
        even, series = peel(series)
        assert odd > 0 and even > 0
        coefficients.extend([odd, even])
        term *= odd/even
        K += term
    assert 1 / K == discrepancy
    if n in (0,1,2,3,10,18):
        print('zero', n, format(float(1-discrepancy), '.12f'))
print('c1..c6', ', '.join(map(str, coefficients[:6])))
print('canonical rational digest n=18', sha256(str(1-discrepancy).encode()).hexdigest())

# Euler numbers from taylor coefficients of sec(z)*cos(z)=1.
E = [1]
for k in range(1, 44):
    E.append(-sum((-1)**(k-j)*comb(2*k,2*j)*E[j] for j in range(k)))
G = S_pi = F(0)
for n in range(22):
    g = F(comb(2*n,n),4**n)
    G += g**2
    S_pi += 4*G**2/((2*n+1)**2*g**2)
    even_gram = [[E[i+j] for j in range(n+1)] for i in range(n+1)]
    odd_gram = [[E[i+j+1] for j in range(n+1)] for i in range(n+1)]
    assert schur(even_gram) == 1/G
    assert schur(odd_gram)/4 == 1/S_pi
print('two independent model Gram checks passed through n=21')

# Exact certificate for the decimal simplification c0>4/5.
# The pi enclosure used here follows, for example, from Machin's identity
# and bounding arctan by successive partial sums in its alternating series.
def atan_recip_bounds(q):
    terms = [F((-1)**k, (2*k+1)*q**(2*k+1)) for k in range(13)]
    return sum(terms[:-1]), sum(terms)
l5,u5 = atan_recip_bounds(5)
l239,u239 = atan_recip_bounds(239)
p_lo, p_hi = F(31415926,10**7), F(31415927,10**7)
assert p_lo < 16*l5-4*u239 < 16*u5-4*l239 < p_hi
lo, hi = F(127484,10**5), F(127485,10**5)
def quadratic(t, p):
    return (p-2)*(8*t*t+t)-12*t-1
assert quadratic(lo,p_hi) < 0 < quadratic(hi,p_lo)
x = (p_lo-2)*lo
exp_lower = sum(x**j/factorial(j) for j in range(9))
low_sq = 2*exp_lower**2/(p_hi*hi**2*(8*hi+1))
assert low_sq > F(4,5)**2
assert 3 * p_lo**2 * F(8015,10000) > F(237,10)
assert low_sq > F(8015,10000)**2
e_lower = sum(F(1,factorial(i)) for i in range(10))
assert p_hi**5/(2*e_lower) < F(751,100)**2
print('rational certificates pass for 0.8, 23.7, 7.51, and 1.27484<t*<1.27485')
