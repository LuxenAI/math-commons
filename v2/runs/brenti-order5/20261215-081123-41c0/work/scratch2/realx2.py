exec(open('realx.py').read().split('random.seed')[0])
import random
random.seed(2); bad=0; cnt=0
for p in [4,5]:
  for trial in range(4000):
    ms=sorted(random.sample(range(1,10),p))
    xs=sorted(Fr(random.randint(1,90),10) for _ in range(p))
    if len(set(xs))<p: continue
    d=det([[f(m,x) for x in xs] for m in ms]); cnt+=1
    if d<0:
        bad+=1
        if bad<10: print(p,ms,[str(x) for x in xs],float(d))
print("bad",bad,cnt)
