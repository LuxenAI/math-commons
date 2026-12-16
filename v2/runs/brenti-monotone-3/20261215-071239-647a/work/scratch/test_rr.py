import sympy as sp, pickle, random, math
from fractions import Fraction
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
syms=[sp.Symbol('a%d'%i) for i in range(6)]
fS0=sp.lambdify([n,c]+syms,S0); fD=sp.lambdify([n,c]+syms,D)
def coeffs(roots):
    p=[Fraction(1)]
    for r in roots:
        q=[Fraction(0)]*(len(p)+1)
        for i,x in enumerate(p):
            q[i]+=x; q[i+1]+=x*r
        p=q
    return p
random.seed(1)
bad0=bad1=0;tot=0
for trial in range(3000):
    N=random.randint(3,14); C=random.randint(0,N)
    roots=[Fraction(math.exp(random.uniform(-4,4))).limit_denominator(1000) for _ in range(N)]
    p=coeffs(roots)
    g=lambda k: p[k] if 0<=k<=N else Fraction(0)
    vals=[g(C+k) for k in range(-3,3)]
    s0=fS0(N,C,*vals); d=fD(N,C,*vals); tot+=1
    if s0<0: bad0+=1
    if d<0:
        bad1+=1
        if bad1<5: print('D<0',N,C,[float(r) for r in roots][:5], float(d))
print(tot,bad0,bad1)
