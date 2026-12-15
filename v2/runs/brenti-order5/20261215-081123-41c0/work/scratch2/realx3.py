exec(open('realx.py').read().split('random.seed')[0])
import random, sys
random.seed(3)
for K in [3,4,5]:
  for a in [1,2,3,5,8]:
    bad=0; cnt=0
    for trial in range(3000):
        ms=[a+i for i in range(K)]
        hi=(a+K)*10
        xs=sorted(Fr(random.randint(1,hi),10) for _ in range(K))
        if len(set(xs))<K: continue
        d=det([[f(m,x) for x in xs] for m in ms]); cnt+=1
        if d<0: bad+=1
    print(K,a,"bad",bad,"of",cnt)
