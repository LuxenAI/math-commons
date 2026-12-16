import sys, itertools
sys.path.insert(0,'scratch')
from coef import Lval
from functools import lru_cache
def ssyt_monomials(nu):
    # monomial expansion of s_nu in 3 vars via Kostka: count SSYT; use determinant formula via a_{nu+delta}/a_delta? simpler: use Jacobi-Trudi with h's
    pass
import sympy as sp
t=sp.symbols('t0:3')
def schur(nu):
    nu=list(nu)+[0]*(3-len(nu))
    num=sp.Matrix(3,3,lambda i,j: t[j]**(nu[i]+2-i)).det()
    den=sp.Matrix(3,3,lambda i,j: t[j]**(2-i)).det()
    return sp.Poly(sp.cancel(num/den),*t)
cache={}
def Lfun(which,n,c,P):
    tot=0
    for mon,co in P.terms():
        a=tuple(mon)
        if which=='D': L=Lval(n,c,1,a)-Lval(n,c,0,a)
        else: L=Lval(n,c,0,a)
        tot+=co*L
    return tot
neg=[]
for n in range(0,8):
    for nu in itertools.product(range(n+1),repeat=3):
        if not (nu[0]>=nu[1]>=nu[2]): continue
        P=cache.get(nu) or schur(nu); cache[nu]=P
        for c in range(0,n+1):
            for w in ('D','S0'):
                v=Lfun(w,n,c,P)
                if v<0: neg.append((w,n,c,nu,v))
print(len(neg),neg[:15])
