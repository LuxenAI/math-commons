import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs import *
import random
random.seed(12345)
def D(r, x, t): return det3([[M(r, x[j]-t[k]) for k in range(3)] for j in range(3)])
# (a) the actual configuration: x_j = c+1+j consecutive integers
neg = []; cnt = 0
for r in range(1, 10):
    for c in range(0, r+8):
        x = [c+1+j for j in range(3)]
        lo, hi = c+1-r-1, c+4
        for _ in range(1500):
            # mix of generic rationals, quarter points and integer points
            mode = random.random()
            if mode < 0.3: t = sorted(Fr(random.randint(4*lo, 4*hi), 4) for _ in range(3))
            elif mode < 0.45: t = sorted(Fr(random.randint(lo, hi)) for _ in range(3))
            else: t = sorted(Fr(random.randint(1000*lo, 1000*hi), 1000) for _ in range(3))
            if not (t[0] < t[1] < t[2]): continue
            cnt += 1
            d = D(r, x, t)
            if d < 0: neg.append((r, c, t, d))
print('consecutive-integer x: tested', cnt, 'negatives', neg[:3])
# (b) general increasing x (not integer spaced): is M_r a TP3 translation kernel?
for r in (1, 2, 3, 4):
    found = None
    for _ in range(200000):
        x = sorted(Fr(random.randint(0, 40*r), 20) for _ in range(3))
        t = sorted(Fr(random.randint(-20*r, 40*r), 20) for _ in range(3))
        if len(set(x)) < 3 or len(set(t)) < 3: continue
        d = D(r, x, t)
        if d < 0: found = (x, t, d); break
    print('r =', r, 'general-x counterexample to TP3:', found)
# explicit M_1 example
print('M_1 example', D(1, [Fr(0), Fr(3,10), Fr(6,10)], [Fr(-1,2), Fr(-1,5), Fr(1,10)]))
