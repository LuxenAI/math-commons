exec(open('realx.py').read().split('random.seed')[0])
import random, sys
random.seed(int(sys.argv[2]))
K=int(sys.argv[1])
for a in [1,2,3,4,5,6]:
    bad=[]
    for trial in range(int(sys.argv[3])):
        ms=[a+i for i in range(K)]
        hi=(a+K-1)
        # cluster points: choose integer cells and fractional parts
        xs=sorted(Fr(random.randint(0,hi-1)*1000+random.choice([random.randint(1,999),random.randint(1,30),random.randint(970,999)]),1000) for _ in range(K))
        if len(set(xs))<K or xs[0]<=0: continue
        d=det([[f(m,x) for x in xs] for m in ms])
        if d<0: bad.append((float(d),[str(x) for x in xs]))
    bad.sort()
    print(K,a,len(bad),bad[:3])
