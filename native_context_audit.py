"""Check both directions by explicitly repricing whole queue tuples."""
from functools import cache
from itertools import groupby, product

import native_context as f
from native_limit import table, pages

if not __debug__:
    raise RuntimeError('Enable assertions')
doc=f.certificate()
a,b,chars,labels,pre=doc
assert (a,b,pre[0])==(391,1000,0)
dot=ord('·')
allkeys={k for k,i,o in labels}
keys={s:sorted(k for k,i,o in labels if (i,o)==s) for s in product((0,1),repeat=2)}
assert len(allkeys)==56 and all(keys.values())


def weight(x,y):
    return f.S*(b*y-a*x)


@cache
def reduction(left,right):
    if left is None or right is None:return 0
    # Compare four possible combinations of the canonical choices.
    e,v=left
    g,w=right
    align=lambda q: {29,30} if q==31 else {q}
    x=(28 if v==20 else 32) if align(v)&align(w) else 0
    y=12*(e==g)
    if e==g and (w==20)==(v==20):y+=14 if v==20 else 18
    return weight(x,y)


@cache
def extend(prev,k):
    e,w=k
    if w==31 and prev and prev[1] in (29,30):new=e,prev[1]
    else:new=k
    return new,weight(41,39) - reduction(prev,k) + (weight(4,4) if w!=20 else 0)


@cache
def h(last,i,o):
    return min(labels[k,i,o]-reduction(k,last) for k in keys[i,o])
for x in allkeys|{None}:
    for z in allkeys:
        assert extend(x,z)[0] in allkeys
        assert reduction(x,z)==reduction(z,x)
        assert extend(x,z)==f.prices(a,b)[1](x,z)
def D(p,q,i):
    d=pre[p]
    for c in q:
        d+=chars[c][i]
        i=int(c==dot)
    return d,i
def forward(p,q,k,i):
    d,o=D(p,q,i)
    return -d-labels[k,i,o]
def reverse(p,q,k,i):
    d,o=D(p,q,i)
    return d+h(k,i,o)
assert f.START==(0,(177,),(15,31),0) and f.END==(0,(),None,0)
assert weight(45,43)+forward(*f.START)==0
local=list(table())
edges,terminal=f.prepare(local,doc)
assert terminal==reverse(*f.END)
special={(p,r,e,m,w) for p,c,r,t,e,m,w in local if c==0}
matched={(p,r,e,m,w) for p,c,r,t,e,m,w in local if p and c and c==t and c!=dot}
assert len(special)==15 and matched==special
assert len([z for z in special if not z[1]])==1
print('Validated',len(allkeys),'labels, special rules',len(special),'terminal',terminal,flush=True)

def out(t):
    return tuple(c for c in (t&65535,t>>16) if c)
def label(e,m,w):
    page=pages(m,w)
    return e,31 if len(page)>1 else page[0]
def fwkey(row):return row[:2]
def rvkey(row):return row[2],out(row[3]),int(row[1]==dot)
nf=nr=0
diff={}
for (p,c),group in groupby(sorted(local,key=fwkey),fwkey):
    rows=list(group)
    for i,tail in product((0,1), ((),(177,),(dot,)) if c else ((),)):
        q=(c,)+tail if c else ()
        priorD,o=D(p,q,i)
        k=keys[i,o][-1]
        state=(p,q,k,i)
        before=forward(*state)
        want=[]
        for _,_,r,t,e,m,w in rows:
            new,cost=extend(k,label(e,m,w))
            nxt=(r,tail+out(t),new,int(c==dot))
            want.append((nxt,cost+forward(*nxt)-before))
            afterD,v=D(r,nxt[1],nxt[-1])
            key=label(e,m,w),i,o,nxt[-1],v
            diff[key]=max(diff.get(key,-10**30),afterD-priorD)
        got=list(edges(state,False))
        assert sorted(got)==sorted(want)
        nf+=len(want)
print('Direct forward checks',nf,flush=True)
for (r,z,i),group in groupby(sorted(local,key=rvkey),rvkey):
    rows=list(group)
    for tail in ((),(dot,)):
        q=tail+z
        last=None if (r,q)==(0,()) else (26,31)
        state=(r,q,last,i)
        before=reverse(*state)
        want=[]
        for p,c,_,_,e,m,w in rows:
            if not c and tail:continue
            new,cost=extend(last,label(e,m,w))
            for j in (0,1):
                prior=(p,(c,)+tail if c else (),new,j)
                want.append((prior,cost+reverse(*prior)-before))
        # Test exactly the chosen suffix length. Additional possibilities
        # with a different number of stripped outputs form separate groups.
        got=[(x,w) for x,w in edges(state,True)
             if len(x[1])==len(tail)+1 or (not q and not x[1])]
        assert sorted(got)==sorted(want)
        nr+=len(want)
print('Direct reverse checks',nr,flush=True)

# Check every possible endpoint label, using direct changes of D.
lo=[10**30,10**30]
n=[0,0]
for (k,i,o,u,v),d in diff.items():
    for last in keys[i,o]:
        after,w=extend(last,k)
        amt=w+labels[last,i,o]-labels[after,u,v]-d
        lo[0]=min(lo[0],amt)
        n[0]+=1
    for last in allkeys|{None}:
        after,w=extend(last,k)
        amt=w+h(after,i,o)-h(last,u,v)-d
        lo[1]=min(lo[1],amt)
        n[1]+=1
assert len(diff)==314 and n==[7129,17898] and min(lo)>=0
print('Direct local classes',len(diff),'checks',n,'minima',lo)
