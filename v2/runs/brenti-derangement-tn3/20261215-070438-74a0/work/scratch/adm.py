import itertools
R=20
d=[[0]*(R+2) for _ in range(R+1)]; d[0][0]=1
for h in range(1,R):
    for j in range(1,R+1): d[h+1][j]=j*d[h][j]+(h+1-j)*d[h][j-1]+h*d[h-1][j-1]
bad=0
for a,b,c in itertools.combinations(range(R+1),3):
  for x,y,z in itertools.combinations(range(R+1),3):
    v=(d[a][x]*(d[b][y]*d[c][z]-d[b][z]*d[c][y])-d[a][y]*(d[b][x]*d[c][z]-d[b][z]*d[c][x])+d[a][z]*(d[b][x]*d[c][y]-d[b][y]*d[c][x]))
    if a>=2 and x>=1: adm = x<=a-1 and y<=b-1 and z<=c-1
    elif a==0 and x==0 and b>=2: adm = y>=1 and y<=b-1 and z<=c-1
    else: adm=False
    if (v>0)!=adm: bad+=1
print("mismatch",bad)
