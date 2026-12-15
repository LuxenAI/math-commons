import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs import *
NM = 150
# warm E cache row by row to avoid deep recursion
for n in range(NM+4):
    for k in range(n+6): E(n,k)
print('S small:', {(n,c): S(n,c) for n in range(3) for c in range(4)})
bad_mono = []; bad_theta = []; bad_nonneg = []; tight = []
for n in range(NM):
    for c in range(n+5):
        s0, s1 = S(n,c), S(n+1,c)
        if s0 < 0: bad_nonneg.append((n,c))
        if s1 < s0: bad_mono.append((n,c))
        if 6*s1 < (c+1)*(c+2)*(c+3)*s0: bad_theta.append((n,c))
        if s0 > 0 and 6*s1 == (c+1)*(c+2)*(c+3)*s0: tight.append((n,c))
print('n<150: nonneg violations', bad_nonneg[:3], 'monotone violations', bad_mono[:3], 'theta-bound violations (all n incl 0,1)', bad_theta[:3], 'tight cases', tight[:5])
