from fractions import Fraction as F
from math import comb, prod


def falling_binomial(x, k):
    v=F(1)
    for i in range(k):
        v *= (x-i)/(i+1)
    return v


def continued_sum(n, N, shift):
    row = [sum(((j+shift)**n for j in range(q)), F(0)) for q in range(n+2)]
    total=F(0)
    for k in range(len(row)):
        total += falling_binomial(N,k)*row[0]
        row=[b-a for a,b in zip(row,row[1:])]
    return total


def det(rows):
    rows=[r[:] for r in rows]
    v=F(1)
    for j in range(len(rows)):
        k=next((i for i in range(j,len(rows)) if rows[i][j]),None)
        if k is None: return F(0)
        if k!=j:
            rows[j],rows[k]=rows[k],rows[j]
            v=-v
        x=rows[j][j]
        v*=x
        for i in range(j+1,len(rows)):
            factor=rows[i][j]/x
            for k in range(j+1,len(rows)): rows[i][k]-=factor*rows[j][k]
    return v


def integrate_unit(values):
    size=len(values)
    h=F(1,size-1)
    total=F(0)
    for i,y in enumerate(values):
        coeff=[F(1)]
        for j in range(size):
            if i==j: continue
            new=[F(0)]*(len(coeff)+1)
            for k,c in enumerate(coeff):
                new[k] -= j*h*c
                new[k+1] += c
            coeff=[c/((i-j)*h) for c in new]
        total+=y*sum(c/(k+1) for k,c in enumerate(coeff))
    return total

B=[F(1)]
for n in range(1,15):
    B.append(-sum(comb(n+1,k)*B[k] for k in range(n))/(n+1))

for r in range(1,7):
    h=det([[F(1,i+j+1) for i in range(r)] for j in range(r)])
    for N in map(F,[-7,-3,-1,0,1,2,3,7,'-7/3','1/3','19/4','41/5']):
        s=[continued_sum(n,N,F(0)) for n in range(2*r-1)]
        v=det([[s[i+j] for i in range(r)] for j in range(r)])
        assert v == h*N**r*prod((N*N-k*k)**(r-k) for k in range(1,r))
print("determinants verified for r = 1..6 at 12 negative, integral and fractional endpoints")
for n in range(12):
    for m in map(F,[-3,0,1,'3/7','11/3',7,23]):
        vals=[]
        for i in range(n+2):
            u=F(i,n+1)
            vals.append(continued_sum(n,m-u,u))
        lhs=integrate_unit(vals)
        rhs=sum(comb(n+1,j)*B[j]*m**(n+1-j) for j in range(n+2))/(n+1)
        assert lhs==rhs
print("averaging verified in degrees 0..11 at seven endpoints by exact interpolation and polynomial integration")
