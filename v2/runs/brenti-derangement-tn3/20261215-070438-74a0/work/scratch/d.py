import itertools, sys
N=int(sys.argv[1]) if len(sys.argv)>1 else 25
D=[[0]*(N+2) for _ in range(N+1)]
D[0][0]=1
for h in range(1,N):
    for j in range(0,N+1):
        v=0
        if j>=1:
            v=j*D[h][j]+(h+1-j)*D[h][j-1]+h*D[h-1][j-1]
        D[h+1][j]=v
for h in range(8): print(D[h][:h+1])
def m3(a,b,c,x,y,z):
    M=[[D[r][s] for s in (x,y,z)] for r in (a,b,c)]
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
bad=0
for a,b,c in itertools.combinations(range(N),3):
    for x,y,z in itertools.combinations(range(N),3):
        if m3(a,b,c,x,y,z)<0: bad+=1; print("neg",a,b,c,x,y,z) if bad<10 else None
print("bad",bad)
