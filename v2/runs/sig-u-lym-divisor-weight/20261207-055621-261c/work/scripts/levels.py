E=[6,4,3,2,1]
N=[1]
for e in E:
    M=[0]*(len(N)+e)
    for i,c in enumerate(N):
        for j in range(e+1): M[i+j]+=c
    N=M
print(N, sum(N))
print([k*n for k,n in enumerate(N)], max(k*n for k,n in enumerate(N)))
