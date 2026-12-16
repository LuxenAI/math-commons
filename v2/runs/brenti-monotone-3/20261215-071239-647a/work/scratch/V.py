import sympy as sp, itertools, numpy as np
x,t=sp.symbols('x t',real=True)
# piecewise functions represented as list of (lo,hi,poly) on [lo,hi)
def conv_with_interval_kernel(f, kern):
    # f, kern: list of pieces; compute convolution (f*kern)(x)=∫ f(t) kern(x-t) dt, piecewise on integer breakpoints
    lo=min(p[0] for p in f)+min(p[0] for p in kern); hi=max(p[1] for p in f)+max(p[1] for p in kern)
    pieces=[]
    for a in range(lo,hi):
        xm=sp.Rational(2*a+1,2)
        expr=0
        for (f0,f1,fp) in f:
            for (k0,k1,kp) in kern:
                # t in [f0,f1], x-t in [k0,k1] -> t in [x-k1,x-k0]
                # on x in [a,a+1): lower=max(f0,x-k1), upper=min(f1,x-k0); determine which is which on this cell
                L = f0 if f0>=a+1-k1 else (x-k1 if a-k1>=f0 else None)
                U = f1 if f1<=a-k0 else (x-k0 if a+1-k0<=f1 else None)
                assert L is not None and U is not None
                # check nonempty on cell
                Lm=L.subs(x,xm) if not isinstance(L,int) else L; Um=U.subs(x,xm) if not isinstance(U,int) else U
                if Um<=Lm: continue
                expr+=sp.integrate(fp.subs(x,t)*kp.subs(x,x-t),(t,L,U))
        pieces.append((a,a+1,sp.expand(expr)))
    return pieces
one=[(0,1,sp.Integer(1))]
ell=[(0,1,x)]
M={1:one}
for q in range(2,6): M[q]=conv_with_interval_kernel(M[q-1],one)
g={0:ell,1:conv_with_interval_kernel(ell,one)}
g[2]=conv_with_interval_kernel(g[1],one)
f={i:M[2+i] for i in range(3)}
for i in range(3): print('f',i,f[i]); print('g',i,g[i])
import pickle; pickle.dump((f,g),open('scratch/fg.pkl','wb'))
