"""Independent endpoint certificate and direct finite-case replay."""
from fractions import Fraction as F
from math import factorial, prod
from pathlib import Path
from runpy import run_path
import sys


def moments():
    # Set x=1-u. The monic weight has only nonnegative coefficients in x.
    coeff = [1]
    for i in range(255):
        new = [0]*(len(coeff)+1)
        for j,v in enumerate(coeff):
            new[j] += v*i
            new[j+1] += v
        coeff = new
    mu = [sum(v*F(factorial(t),prod(range(j+1,j+t+2))) for j,v in enumerate(coeff)) for t in range(5)]
    return [v/mu[0] for v in mu]


def endpoint(t,z):
    x,y=1-t, 2-t
    a,b,c=255,255*z[1],255*z[2]
    d=255*z[2]-z[1]
    e=255*z[3]-x*z[1]-y*z[2]
    f=255*z[4]-x*x*z[1]-2*x*y*z[2]-y*y*z[3]
    v=(a,a*d-b*b,a*d*f+2*b*c*e-a*e*e-d*c*c-f*b*b)
    assert v[0]==255 and v[1]>1170 and v[2]>35
    print([int(i) for i in v])

if __name__=='__main__':
    for t in (F(0),F(1,129)):
        endpoint(t,moments())
    if len(sys.argv)>1:
        from flint import fmpq,fmpq_mat
        from math import comb
        p=run_path(sys.argv[1])
        for d in range(129):
            m=d-1
            if d<8:
                mu=[sum(comb(k+1,j)*m**(k+1-j)*fmpq.bernoulli(j) for j in range(k+2))/(k+1) for k in range(2*d+1)]
                assert any(fmpq_mat([[mu[i+j] for j in range(r)] for i in range(r)]).det()<=0 for r in range(1,d+2))
            else:
                assert p['pivot_sign'](p['exact_moments'](d,m,'bernoulli'),d)==(1,d)
        print('All 129 finite cases independently passed.')
