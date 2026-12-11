from pathlib import Path
import runpy
from collections import Counter
lib=runpy.run_path(str(Path(__file__).with_name("one-split-pair.py")))
for p,expected in ((5,(0,0)),(11,(0,0)),(17,(12,8))):
 h=(p+1)//3
 table=Counter()
 for x in lib['rows'](p,1):
  if x[1]==x[-1]:continue
  a=3-x[1]-x[-1];x=tuple((v-a)%3 for v in x)
  if (x[1],x[-1])!=(1,2):continue
  key=tuple((e%4,w) for e,w in lib['profile'](x));table[key]+=1
 bal=Counter()
 for y in lib['rows'](p,2):
  colors=[3-y[i]-y[-i] for i in range(1,p//2+1) if y[i]!=y[-i]]
  if colors[0]!=colors[1]:continue
  key=tuple(((2*h-2-e)%4,-w) for e,w in lib['profile'](y));bal[y.count(colors[0])]+=table[key]
 lib["need"]((bal[h],bal[h-1])==expected,"literal balanced parity counts")
 print(p,bal)
