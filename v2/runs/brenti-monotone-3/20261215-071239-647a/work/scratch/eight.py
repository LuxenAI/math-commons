import itertools
N=40
E=[[1]]
for m in range(1,N+6):
    prev=E[-1]; row=[]
    for k in range(m+1):
        v=(k+1)*prev[k] if k<=m-1 else 0
        if k>=1: v+=(m-k+1)*prev[k-1]
        row.append(v)
    E.append(row)
def e(m,k): return E[m][k] if 0<=k<=m else 0
def det3(M):
    (a,b,c),(d,ee,f),(g,h,i)=M
    return a*(ee*i-f*h)-b*(d*i-f*g)+c*(d*h-ee*g)
# row m+1 entry k = (k+1) e(m,k) + (m+2-k) e(m,k-1)
neg={}
for n in range(0,N):
    for c in range(0,n+1):
        for ch in itertools.product([0,1],repeat=3):
            M=[]
            for i in range(3):
                m=n+i
                if ch[i]==0: M.append([(c+j+1)*e(m,c+j) for j in range(3)])
                else: M.append([(m+2-c-j)*e(m,c+j-1) for j in range(3)])
            v=det3(M)
            if v<0: neg[ch]=neg.get(ch,0)+1
print(neg)
from collections import defaultdict
negs=defaultdict(int)
for n in range(0,N):
    for c in range(0,n+1):
        vals={}
        for ch in itertools.product([0,1],repeat=3):
            M=[]
            for i in range(3):
                m=n+i
                if ch[i]==0: M.append([(c+j+1)*e(m,c+j) for j in range(3)])
                else: M.append([(m+2-c-j)*e(m,c+j-1) for j in range(3)])
            vals[ch]=det3(M)
        by=defaultdict(int)
        for ch,v in vals.items(): by[sum(ch)]+=v
        for s in by:
            if by[s]<0: negs[('weight',s)]+=1
        if sum(vals.values())-vals[(0,0,0)]<0: negs['rest']+=1
        if vals[(0,1,0)]+vals[(1,0,0)]<0: negs['010+100']+=1
        if vals[(1,0,1)]+vals[(0,1,1)]<0: negs['101+011']+=1
        if vals[(1,0,1)]+vals[(1,1,0)]<0: negs['101+110']+=1
print(dict(negs))
