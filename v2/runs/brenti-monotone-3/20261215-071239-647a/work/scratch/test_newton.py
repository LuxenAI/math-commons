import sympy as sp, pickle, random, math
from math import comb
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
syms=[sp.Symbol('a%d'%i) for i in range(6)]
fS0=sp.lambdify([n,c]+syms,S0); fD=sp.lambdify([n,c]+syms,D)
random.seed(2)
cnt0=cnt1=0
for t in range(20000):
    N=random.randint(6,40); C=random.randint(3,N-3)
    # log-concave x: x_k = exp(-sum of increasing slopes)
    slopes=sorted([random.uniform(-3,3) for _ in range(6)])
    lx=[0]
    for s in slopes[:5]: lx.append(lx[-1]+ -s)  # decreasing increments -> concave
    # lx concave? increments -slopes sorted ascending slopes -> increments decreasing: concave yes
    a=[comb(N,C-3+k)*math.exp(lx[k]) for k in range(6)]
    if fS0(N,C,*a)<0: cnt0+=1
    if fD(N,C,*a)<0: cnt1+=1
print(cnt0,cnt1)
