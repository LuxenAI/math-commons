from fractions import Fraction
from math import factorial, log10
def V(m):
    p=1
    for s in range(m): p*=factorial(s)
    return p
for m in range(1,6):
    n0=600-m+1   # computation covers n<=n0
    n=n0+1
    f=factorial(m)
    R=Fraction(f**(m+1)*(n+m+1)**(m*(m-1)//2)*(m-1)**(n+m), V(m)*m**(n+m))
    # monotone for n>=n0+1 if ((n+m+2)/(n+m+1))^(m(m-1)/2)*(m-1)/m<1
    mono=Fraction((n+m+2)**(m*(m-1)//2)*(m-1),(n+m+1)**(m*(m-1)//2)*m)
    print(m,n,"R<1:",R<1, "log10R=%.2f"%(log10(R.numerator)-log10(R.denominator)) if R>0 else 0,"mono<1:",mono<1)
