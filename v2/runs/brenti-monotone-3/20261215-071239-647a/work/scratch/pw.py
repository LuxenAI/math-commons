import sympy as sp
x,t=sp.symbols('x t',real=True)
# piecewise poly on integer cells: dict a -> poly on [a,a+1)
def conv1(f):
    # (f * 1_[0,1])(x) = ∫_{x-1}^{x} f(t) dt
    out={}
    keys=sorted(f)
    lo,hi=keys[0],keys[-1]+1
    # antiderivative F continuous
    F={}; acc=sp.Integer(0)
    for a in range(lo,hi):
        p=f.get(a,sp.Integer(0))
        P=sp.integrate(p.subs(x,t),(t,a,x))+acc
        F[a]=sp.expand(P); acc=P.subs(x,a+1)
    def Fx(a,arg):  # F evaluated at arg where arg in cell a
        if a<lo: return sp.Integer(0)
        if a>=hi: return acc
        return F[a].subs(x,arg)
    for a in range(lo,hi+1):
        out[a]=sp.expand(Fx(a,x)-Fx(a-1,x-1))
    return out
def ev(f,v):
    import math
    a=math.floor(v)
    return f[a].subs(x,v) if a in f else 0
def B(q):
    f={0:sp.Integer(1)}
    for _ in range(q-1): f=conv1(f)
    return f
def times_x(f): return {a:sp.expand(x*p) for a,p in f.items()}
def convpow(f,k):
    for _ in range(k): f=conv1(f)
    return f
