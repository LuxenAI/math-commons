"""Exact regressions for top coordinates at continued grid lengths, including the E=x Delta identity."""
from fractions import Fraction as Q
from math import comb, factorial, prod


def b(x, degree):
    return prod((x+i for i in range(degree)), start=Q(1)) / factorial(degree)


def rho(ell, index):
    return prod((Q(ell+1+i, 2*ell+2+i) for i in range(index)), start=Q(1))


def choose(x, r):
    return prod((x-i for i in range(r)), start=Q(1)) / factorial(r)


def grid_moments(n, max_degree):
    # Discrete primitive of a falling factorial, using Stirling numbers.
    stirling = [1]
    moments = []
    for degree in range(max_degree+1):
        moments.append(sum(c*factorial(s)*choose(n, s+1) for s,c in enumerate(stirling)))
        stirling = [0] + [stirling[s-1]+s*stirling[s] for s in range(1,degree+1)] + [1]
    return moments


def inner(left, right, mu):
    return sum(a*b_*mu[i+j] for i,a in enumerate(left) for j,b_ in enumerate(right))


def orthogonal_basis(n, d):
    mu = grid_moments(n, 2*d)
    polys, norms = [], []
    for j in range(d+1):
        p = [Q(0)]*j + [Q(1)]
        for q,h in zip(polys,norms):
            coefficient = inner(p,q,mu)/h
            for i,val in enumerate(q):
                p[i] -= coefficient*val
        polys.append(p)
        norms.append(inner(p,p,mu))
    return mu,polys,norms


def shifted_coeffs(p, u):
    return [sum(c*comb(i,j)*u**(i-j) for i,c in enumerate(p) if i>=j)
            for j in range(len(p))]


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    for m in (2,3,5,7):
        for r in (1,3,4):
            k,d=m-1,m-1+r
            p=[Q((-1)**i*(i*i+1), i+1) for i in range(d+1)]
            def f(x):
                return sum((-1)**(k-a)*comb(k,a)*sum(c*(x+a)**n for n,c in enumerate(p))
                           for a in range(k+1))/factorial(k)
            # b_s(-i)=(-1)^s binomial(i,s).
            vals=[f(-i) for i in range(r+1)]
            fcoeff=[sum((-1)**i*comb(s,i)*vals[i] for i in range(s+1)) for s in range(r+1)]
            for u in (Q(1,7),Q(1,2),Q(6,7)):
                mu,polys,norms=orthogonal_basis(m-u,d)
                translated=shifted_coeffs(p,u)
                for j in range(r+1):
                    ell=k+j
                    exact=inner(translated,polys[ell],mu)/norms[ell]
                    scale=Q(factorial(k),factorial(ell))
                    formula=scale*sum(fcoeff[s]*rho(ell,s-j)*b(u+j,s-j) for s in range(j,r+1))
                    assert formula==exact
                    prefactor=prod(range(2*m,2*m+2*j))/prod((Q(m+i) for i in range(j)),start=Q(1))
                    resolver=scale*prefactor*sum(
                        fcoeff[s]*rho(k,s)*b(u+j,s-j) /
                        prod((2*m+s+i for i in range(j)),start=Q(1))
                        for s in range(j,r+1))
                    assert resolver==exact
    print("Three projections agree on all tested modes at 36 fractional grids.")
    print("Checked directly against signed rational Gram-Schmidt, including adjacent negative norms.")


if __name__ == '__main__':
    main()
