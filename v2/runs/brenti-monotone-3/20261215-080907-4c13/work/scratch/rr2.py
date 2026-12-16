import random
from fractions import Fraction
exec(open('scratch/rr.py').read().split('random.seed')[0])
random.seed(2)
vals=[0,1,2,3,5,7,10,30,100,1000,10**5]
cnt=0
for trial in range(40000):
    n=random.randint(1,12)
    roots=[]
    for _ in range(n):
        a=random.choice(vals); b=random.choice(vals[1:])
        roots.append(Fraction(a,b))
    f=[Fraction(1)]
    for r in roots:
        g=[Fraction(0)]*(len(f)+1)
        for i,a in enumerate(f):
            g[i]+=a*r; g[i+1]+=a
        f=g
    for c,S0,S1 in check(f):
        if S1<S0:
            cnt+=1
            if cnt<5: print("counter n",n,"c",c,[float(r) for r in roots], float(S0),float(S1))
            break
print("done",cnt)
