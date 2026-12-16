# Coefficient of r^mu in S_{n,c}(f), f=prod(t+r_i), mu has alpha 3's, beta 2's, gamma 1's, delta 0's.
from math import comb, factorial
from functools import lru_cache
def Tpow(i,n,a):
    # coefficients of T_{n+i-1}...T_n t^a as dict exponent->coef
    p={a:1}
    for s in range(i):
        m=n+s; q={}
        for e,v in p.items():
            q[e]=q.get(e,0)+(e+1)*v
            q[e+1]=q.get(e+1,0)+(m+1-e)*v
        p=q
    return p
def det3(M):
    (a,b,c),(d,f,g),(h,i,j)=M
    return a*(f*j-g*i)-b*(d*j-g*h)+c*(d*i-f*h)
def Lval(n,c,shift,a):
    # det of rows i=0..2: window of T^{i+shift} t^{a_i}, base level n
    M=[]
    for i in range(3):
        p=Tpow(i+shift,n,a[i])
        M.append([p.get(c+j,0) for j in range(3)])
    return det3(M)
def multinom(n,ks):
    if any(k<0 for k in ks) or sum(ks)!=n: return 0
    r=factorial(n)
    for k in ks: r//=factorial(k)
    return r
def Ncoef(a,delta,gamma,beta):
    ap=[x-delta for x in a]
    if any(x<0 for x in ap) or sum(ap)!=2*gamma+beta: return 0
    tot=0
    for g0 in range(gamma+1):
        for g1 in range(gamma+1-g0):
            g2=gamma-g0-g1
            # e2 factor missing t_j counted g_j; contributes to t_j: gamma-g_j
            b=[ap[0]-(gamma-g0),ap[1]-(gamma-g1),ap[2]-(gamma-g2)]
            if min(b)<0: continue
            tot+=multinom(gamma,[g0,g1,g2])*multinom(beta,b)
    return tot
def coef(which,n,c,alpha,beta,gamma):
    delta=n-alpha-beta-gamma
    assert delta>=0
    tot=0
    for a0 in range(c-4,c+3):
        for a1 in range(c-4,c+3):
            for a2 in range(c-4,c+3):
                if min(a0,a1,a2)<0: continue
                N=Ncoef((a0,a1,a2),delta,gamma,beta)
                if N==0: continue
                if which=='S0': L=Lval(n,c,0,(a0,a1,a2))
                elif which=='S1': L=Lval(n,c,1,(a0,a1,a2))
                else: L=Lval(n,c,1,(a0,a1,a2))-Lval(n,c,0,(a0,a1,a2))
                tot+=N*L
    return tot
if __name__=="__main__":
    import sympy as sp
    # validate vs sympy for n=4
    n=4
    r=sp.symbols('r1:5'); t=sp.Symbol('t')
    exec(open('scratch/roots.py').read().split('for n in range')[0])
    f=sp.Poly(sp.prod([t+ri for ri in r]),t).all_coeffs()[::-1]
    R=rows_from(f,n,3)
    get=lambda i,k: R[i][k] if 0<=k<len(R[i]) else 0
    ok=True
    for c in range(0,n+1):
        M0=sp.Matrix(3,3,lambda i,j:get(i,c+j)); M1=sp.Matrix(3,3,lambda i,j:get(i+1,c+j))
        P=sp.Poly(sp.expand(M1.det()-M0.det()),*r)
        for mon,co in P.terms():
            al=mon.count(3);be=mon.count(2);ga=mon.count(1)
            if coef('D',n,c,al,be,ga)!=co: ok=False;print("mismatch",c,mon,co,coef('D',n,c,al,be,ga))
        # also zero coefficients
        for al in range(n+1):
            for be in range(n+1-al):
                for ga in range(n+1-al-be):
                    mon=tuple([3]*al+[2]*be+[1]*ga+[0]*(n-al-be-ga))
                    if P.coeff_monomial(sp.prod([ri**e for ri,e in zip(r,mon)]))!=coef('D',n,c,al,be,ga): ok=False
    print("valid",ok)
