import json
N=60
cd=lambda a,b:-(-a//b)
def mu_formula(r,s,N):
    return min((cd(r,d)+cd(s,d)-1)*d for d in range(1,N+1) if N%d==0)
def construct(r,d,N):
    q=N//d; k=cd(r,d)
    els=[(j+q*t)%N for j in range(k) for t in range(d)]
    return sorted(els[:r])
def sumset(A,B,N): return sorted({(a+b)%N for a in A for b in B})
rows=[]
for r in range(1,N+1):
  for s in range(1,N+1):
    m=mu_formula(r,s,N); cdv=min(N,r+s-1)
    if m<cdv:
      d=min(d for d in range(1,N+1) if N%d==0 and (cd(r,d)+cd(s,d)-1)*d==m)
      A=construct(r,d,N); B=construct(s,d,N)
      assert len(A)==r and len(B)==s and len(sumset(A,B,N))==m
      rows.append({"r":r,"s":s,"mu":m,"cd_bound":cdv,"d":d,"A":A,"B":B})
print("deficient:",len(rows))
json.dump({"N":N,"count":len(rows),"pairs":rows},open("cert/deficient_pairs.json","w"))
# brute-force sanity check of formula in small cyclic groups
for n in range(2,13):
    best={}
    full=(1<<n)-1
    def ss(a,b):
        res=0
        for i in range(n):
            if b>>i&1: res|=((a<<i)|(a>>(n-i)))&full
        return res
    for a in range(1,1<<n,2):
        ra=bin(a).count('1')
        for b in range(1,1<<n,2):
            rb=bin(b).count('1')
            c=bin(ss(a,b)).count('1')
            if best.get((ra,rb),99)>c: best[(ra,rb)]=c
    ok=all(best[(r,s)]==mu_formula(r,s,n) for r in range(1,n+1) for s in range(1,n+1))
    print(n,ok)
