N=60
E=[[0]*(N+5) for _ in range(N+5)]
E[0][0]=1
for n in range(1,N+5):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>=1 else 0)
def det3(m):
    a,b,c=m[0];d,e,f=m[1];g,h,i=m[2]
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
def S(n,c): return det3([[E[n+i][c+j] for j in range(3)] for i in range(3)])
bad=[]
for c in range(0,40):
    for n in range(0,50):
        if S(n,c)>S(n+1,c): bad.append((n,c,S(n,c),S(n+1,c)))
print(bad[:20])
for c in range(5):
    print(c,[S(n,c) for n in range(8)])
from fractions import Fraction
viol=0
minratio={}
for c in range(0,30):
    for n in range(c,45):
        s0,s1,s2=S(n,c),S(n+1,c),S(n+2,c)
        if s1*s1<s0*s2: viol+=1
        r=Fraction(s1,s0)
        if c not in minratio or r<minratio[c][0]: minratio[c]=(r,n)
print('logconc viol',viol)
for c in range(0,30,3): print(c, float(minratio[c][0]), minratio[c][1], (c+1)*(c+2)*(c+3))
