import json
from math import factorial
def parts(n,maxp):
    if n==0: yield (); return
    for p in range(min(n,maxp),0,-1):
        for r in parts(n-p,p): yield (p,)+r
def conj(l): return tuple(sum(1 for x in l if x>j) for j in range(l[0])) if l else ()
def f(l):
    c=conj(l); h=1
    for i,r in enumerate(l):
        for j in range(r): h*=(r-j-1)+(c[j]-i-1)+1
    return factorial(sum(l))//h
out=[]; tot=0
for l in parts(14,14):
    if l[0]==4 and len(l)==5:
        odd=sum(1 for x in conj(l) if x%2)
        if odd==2:
            out.append({"shape":list(l),"conjugate":list(conj(l)),"f":f(l)}); tot+=f(l)
print(out,tot)
json.dump({"n":14,"shapes":out,"total":tot},open("cert/shapes.json","w"),indent=1)
