import sys
sys.path.insert(0,'scratch')
from coef import coef
for ga in range(0,4):
  for be in range(0,16):
    out=[]
    for c in range(0,be+ga+3):
        v=coef('S0',be+ga+1,c,1,be,ga)  # alpha=1, delta=0? n=al+be+ga+de -> de=0
        if v: out.append((c,v))
    print("ga",ga,"be",be,out)
