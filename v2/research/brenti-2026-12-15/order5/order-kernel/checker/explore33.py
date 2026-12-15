import sys
sys.argv=['x']
import importlib.util
spec=importlib.util.spec_from_file_location('v',os.path.join(os.path.dirname(os.path.abspath(__file__)),'verify.py'))
v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
from fractions import Fraction
import itertools, random
k=v.Kernel(3,3)
for t in itertools.combinations_with_replacement(range(5),3):
    try: v.check_top(k,tuple(t),[-1])
    except v.CertError as e: print(t,e)
# denser search in the failing tops
rng=random.Random(1)
def K(s): return v.det_frac([[v.M_direct(3+i,x) for x in s] for i in range(3)])
for den in (16,32,64):
    best=None
    for t in [(0,0,0),(0,0,1),(0,1,1),(1,1,1),(0,0,2),(0,1,2)]:
        pts=[ [Fraction(c*den+u,den) for u in range(den)] for c in t]
        for s in itertools.product(*pts):
            if not (s[0]<s[1]<s[2]): continue
            val=K(s)
            if val<0 and (best is None or val<best[0]): best=(val,s)
    print(den,best)
