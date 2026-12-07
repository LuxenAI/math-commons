import sys, math
fn=sys.argv[1]; mask=int(sys.argv[2])
low={}; 
for line in open(fn):
    t=line.split()
    if t[0]=='L': low[int(t[1])]=(int(t[2]),int(t[3]),int(t[4]))
    elif int(t[1])==mask:
        terms=list(map(int,t[5:])); F=0; g=0
        for o,c in zip(terms[0::2],terms[1::2]):
            k=low[o][0]
            if k==0: pass
            elif k==1: F+=c
            else: g=math.gcd(g,c); print('  orbit size',k,'rep',low[o][1],'coef',c)
        print('F=',F,'g=',g,'F mod g=',F%g if g else None)
