import sympy as sp
n,c=sp.symbols('n c')
X=sp.symbols('x0:7')  # x_i = E(n, c-4+i) ; index offset
def x(k): # k relative to c
    return X[k+4]
def nxt(f,m):  # f row m -> row m+1 ; f(k) relative to c
    return lambda k: (c+k+1)*f(k)+(m+2-(c+k))*f(k-1)
def safe(f):
    def g(k):
        return f(k) if k>=-4 else 0
    return g
y=nxt(x,n); z=nxt(y,n+1); w=nxt(z,n+2)
M0=sp.Matrix([[x(j) for j in range(3)],[y(j) for j in range(3)],[z(j) for j in range(3)]])
M1=sp.Matrix([[y(j) for j in range(3)],[z(j) for j in range(3)],[w(j) for j in range(3)]])
S0=sp.expand(M0.det()); S1=sp.expand(M1.det())
D=sp.expand(S1-S0)
print(sorted(D.free_symbols,key=str))
P=sp.Poly(D,*X)
for mon,co in P.terms():
    print(mon, sp.factor(co))
