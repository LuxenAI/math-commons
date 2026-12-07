# Count labelled connected graphs whose blocks are complete graphs or odd cycles
# via rooted EGF R(x) = x * exp(B'(R(x))), C_n = R_n / n (coefficient-wise n! scaling).
from fractions import Fraction as F
from math import factorial
N=12
def blocks(n):  # number of labelled blocks on n labelled vertices
    if n<2: return 0
    b=1  # K_n
    if n>=5 and n%2==1: b+=factorial(n-1)//2  # odd cycles C_n (C_3=K_3 already)
    return b
# B'(y) = sum_{n>=2} b_n y^{n-1}/(n-1)!
Bp=[F(0)]*(N+1)
for n in range(2,N+2):
    if n-1<=N: Bp[n-1]=F(blocks(n),factorial(n-1))
def mul(a,b):
    c=[F(0)]*(N+1)
    for i,x in enumerate(a):
        if x:
            for j in range(N+1-i): c[i+j]+=x*b[j]
    return c
def compose(f,g): # f(g), g[0]=0
    res=[F(0)]*(N+1); p=[F(1)]+[F(0)]*N
    for k in range(N+1):
        if f[k]: res=[r+f[k]*q for r,q in zip(res,p)]
        p=mul(p,g)
    return res
def exp_(a): # a[0]=0
    e=[F(0)]*(N+1); e[0]=F(1)
    # e' = a' e
    for n in range(1,N+1):
        e[n]=sum(k*a[k]*e[n-k] for k in range(1,n+1))/n
    return e
R=[F(0)]*(N+1)
for it in range(N+1):
    E=exp_(compose(Bp,R))
    R=[F(0)]+E[:N]
for n in range(1,N+1):
    rn=R[n]*factorial(n); cn=rn/n
    assert cn.denominator==1
    print(n,cn.numerator)
