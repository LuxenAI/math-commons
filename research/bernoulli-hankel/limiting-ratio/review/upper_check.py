"""Independent checks of the arcsine transform and the sharp constant."""

import cmath
import math
from fractions import Fraction as F


def exact_moment_check(a, b):
    # At infinity put t=1/z. The right-hand square root R satisfies
    # R(t)^2=(1-a*t)/(1-b*t), R(0)=1.
    root_coefficients = [F(1)]
    for k in range(1, 22):
        cross_terms = sum(root_coefficients[j] * root_coefficients[k-j]
                          for j in range(1, k))
        coefficient = ((b-a) * b**(k-1) - cross_terms) / 2
        root_coefficients.append(coefficient)
        # Substitute x=a+(b-a)y. The moments of dy/(pi*sqrt(y*(1-y)))
        # are binom(2j,j)/4^j by the elementary Wallis integral.
        moment = (b-a) * sum(
            math.comb(k-1, j) * a**(k-1-j) * (b-a)**j
            * F(math.comb(2*j+2, j+1), 4**(j+1)) for j in range(k)
        )
        assert moment == coefficient


def check_quadrature():
    a, b = 0.13, 0.74
    count = 32768
    step = math.pi / (2*count)
    for z in (-1+0.03j, a+0.0001j, 0.48+0.001j, b+0.0001j,
              0.91+0.01j, 2+1j, 100+10j):
        # x=a+(b-a)sin^2(theta) removes the endpoint singularities.
        weighted_sum = 0j
        for j in range(count):
            y = math.sin((j+0.5)*step)**2
            weighted_sum += (2*(b-a)*y)/(a+(b-a)*y-z)
        ratio = cmath.sqrt((z-a)/(z-b))
        assert ratio.real > 0
        assert abs(weighted_sum*step - math.pi*(1-ratio)) < 3e-10


def constant_bracket():
    def bounds(x):
        # Positive atanh series, bounded tail by its first coefficient
        # times the geometric series in x^2.
        terms = 125
        power = x*x
        total = F(0)
        for j in range(terms):
            total += power/(2*j+1)
            power *= x*x
        return total, total + power/((2*terms+1)*(1-x*x))

    lo, hi = F("0.8335565596009646"), F("0.8335565596009648")
    assert bounds(lo)[1] < 1 < bounds(hi)[0]
    c = float((lo+hi)/2)
    b = 1-c*c
    # t=b+(1-b)*y^2 eliminates the singularity at b.
    count = 16384
    integrand_sum = sum(
        2*math.sqrt((1-b)*(b+(1-b)*((j+0.5)/count)**2))
        for j in range(count)
    )
    assert abs(integrand_sum/count - 1/c) < 5e-10
    print(f"0.8335565596009646 < c < 0.8335565596009648; 1/c ~ {1/c:.15f}")


for endpoints in ((F(1, 13), F(2, 7)), (F(1, 4), F(9, 10)),
                  (F(0), F(1)), (F(-3, 2), F(1, 2))):
    exact_moment_check(*endpoints)
print("84 exact rational Laurent coefficients agree with weighted arcsine moments")
check_quadrature()
print("7 upper-half-plane quadratures agree, including near both endpoints")
constant_bracket()
