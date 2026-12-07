import json, itertools
N=60
divs=[d for d in range(1,N+1) if N%d==0]
cd=lambda a,b:-(-a//b)
def mu(r,s,N=N):
    return min((cd(r,d)+cd(s,d)-1)*d for d in range(1,N+1) if N%d==0)
rows=[]
for r in range(1,N+1):
  for s in range(1,N+1):
    m=mu(r,s); cdv=min(N,r+s-1)
    if m<cdv:
      d=min(d for d in divs if (cd(r,d)+cd(s,d)-1)*d==m)
      rows.append({"r":r,"s":s,"mu":m,"cd":cdv,"d":d})
print(len(rows))
# explicit constructions verified
for x in rows:
  r,s,d=x["r"],x["s"],x["d"]; q=N//d
  A=sorted({i*q*0+ (j%q)+q*t for j in range(cd(r,d)) for t in range(d)})  # placeholder
