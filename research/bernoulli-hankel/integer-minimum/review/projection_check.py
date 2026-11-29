"""Independent exact reversal of the top-mode projection and the norm product."""
from fractions import Fraction as Q
from math import factorial, prod, comb


def rising(x, n):
    return prod((x+i for i in range(n)), start=Q(1))


def falling(x, n):
    return prod((x-i for i in range(n)), start=Q(1))


def rho(k, a):
    return rising(k+1,a)/rising(2*k+2,a)


def falling_coordinate(k, i, t, u):
    # Directly evaluate the beta-binomial continuation on C(x+u,t).
    return sum(falling(u,t-h)*falling(-u-i,h)*rho(k+i,h) /
               (factorial(t-h)*factorial(h)) for h in range(t+1))


def norm(k, N):
    return Q(factorial(k)**4,factorial(2*k)*factorial(2*k+1))*prod(
        N-j for j in range(-k,k+1))


for m in range(2, 10):
    k=m-1
    for R in range(1,min(m,7)+1):
        for u in (Q(1,8),Q(1,2),Q(7,8)):
            N=m-u
            for j in range(R+1):
                for s in range(j,R+1):
                    t=s-j
                    # b_t(X+u+j) = C(X+u+s-1,t), by Vandermonde.
                    direct=sum(falling_coordinate(k,j,h,u)*comb(s-1,t-h)
                               for h in range(t+1)) if s else Q(1)
                    expected=rho(k+j,t)*rising(u+j,t)/factorial(t)
                    assert direct == expected
                    assert rho(k+j,t)/rho(k,s) == rising(2*m,2*j)/(
                        rising(m,j)*rising(2*m+s,j))
                tail=Q(factorial(k),factorial(k+j))**2*abs(norm(k+j,N)/norm(k,N))
                assert tail <= Q(R,6*m)**j
print("Newton-basis reconstruction, projection ratios, and tail bound passed for 2<=m<=9, all tested top modes, and three fractional junctions.")
