from fractions import Fraction as F
from math import comb

def poly(*a):
    a=list(map(F,a))
    while a and not a[-1]:
        a.pop()
    return a

def add(p,q):
    n=max(len(p),len(q))
    return poly(*((p[i] if i<len(p) else 0)+(q[i] if i<len(q) else 0) for i in range(n)))

def scale(p,c):
    return poly(*(c*t for t in p))

def mul(p,q):
    a=[F(0)]*(len(p)+len(q)-1)
    for i,u in enumerate(p):
        for j,v in enumerate(q):
            a[i+j]+=u*v
    return poly(*a)

def value(p,x):
    s=F(0)
    for t in reversed(p):
        s=s*x+t
    return s

def shift(p,x):
    q=[]
    for t in reversed(p):
        q=add(mul(q,poly(x,1)),poly(t))
    return q

def delta(p):
    return add(shift(p,1),scale(p,-1))

def integral01(p):
    return sum(t/(i+1) for i,t in enumerate(p))

def primitive_at(p,m):
    q=[]
    while p:
        i=len(p)
        term=[F(0)]*i+[p[-1]/i]
        q=add(q,term)
        p=add(p,scale(delta(term),-1))
    return add(q,[-value(q,m)])

def negative_remainder(p,q):
    r=p
    while len(r)>=len(q):
        r=add(r,[F(0)]*(len(r)-len(q))+scale(q,-r[-1]/q[-1]))
    return scale(r,-1)

def sturm_total(p):
    der=poly(*(i*p[i] for i in range(1,len(p))))
    seq=[p,der]
    while r:=negative_remainder(*seq[-2:]):
        seq.append(r)
    def variations(x):
        signs=[(q[-1] * x**(len(q)-1))>0 for q in seq]
        return sum(l!=r for l,r in zip(signs,signs[1:]))
    return variations(-1)-variations(1)

def moment_functional(p,m):
    # Integral of the interpolating Bernoulli polynomial is independently
    # equivalent to its exponential-series recurrence.
    b=[F(1)]
    for n in range(1,len(p)+1):
        b.append(F(m)**n-sum(F(comb(n+1,j))*b[j]/(n+1) for j in range(n)))
    return sum(t*b[i+1]/(i+1) for i,t in enumerate(p))

x=poly(0,1)
g=poly(0,-1,1)  # x(x-1), the common real factor of the difference
rising=poly(1,1)
falling=poly(-2,1)
for P in ([F(1)],poly(F(5,4),-1,1)):
    # Q=x*(x(x-1)(x-2))^2*P(x)^2; the quadratic P has roots 1/2 +/- i.
    prod=mul(mul(g,falling),P)
    Q=mul(x,mul(prod,prod))
    R=add(mul(mul(mul(rising,rising),rising),mul(shift(P,1),shift(P,1))),
          scale(mul(mul(x,mul(falling,falling)),mul(P,P)),-1))
    assert delta(Q)==mul(mul(g,g),R)
    assert value(R,0)>0 and sturm_total(R)==0
    assert value(Q,2)==0 and integral01(Q)>0
    assert moment_functional(delta(Q),2)==-integral01(Q)
    print("lower m=2; degree(Q), degree(R), distinct real zeros(R), L_2(delta Q):",
          len(Q)-1,len(R)-1,sturm_total(R),moment_functional(delta(Q),2))

p=mul(g,poly(-F(1,14),1))
p2=mul(p,p)
W=primitive_at(p2,2)
assert delta(W)==p2 and value(W,2)==0
assert integral01(W)>0 and moment_functional(p2,2)==-integral01(W)
t=next(F(i,64) for i in range(1,64) if value(W,F(i,64))>0)
assert all(value(W,t+j)>0 for j in range(3))
assert all(value(W,j)<=0 for j in range(3))
print("upper m=2; L_2(p^2), t, signs at j+t and integer j:",
      moment_functional(p2,2),t, [value(W,j+t)>0 for j in range(3)],[value(W,j)<=0 for j in range(3)])

for a,b in ((F(0),F(1)),(F(1,8),F(7,8)),(F(2,9),F(1,3)),(F(3,7),F(13,15))):
    ell=b-a
    moments=[]
    for k in range(25):
        moments.append(ell*sum(F(comb(k,j)*comb(2*j+2,j+1),4**(j+1))*a**(k-j)*ell**j for j in range(k+1)))
    S=[F(1)]+moments
    assert mul(poly(1,-b),mul(S,S))[:26]==[F(1),-a]+[F(0)]*24
print("arcsine transform: coefficients through (1/z)^25 on 4 rational intervals verified")
