import sympy as sp, pickle
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
syms=[sp.Symbol('a%d'%i) for i in range(6)]
P=sp.Poly(D,*syms)
for m,co in P.terms():
    print(m, sp.factor(co))
print('---S0')
for m,co in sp.Poly(S0,*syms).terms():
    print(m, sp.factor(co))
