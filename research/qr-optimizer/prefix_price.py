"""Check the two-unit Byte to shared Hanzi prefix bound."""
from collections import Counter
from bound224 import mask
from mappings import alphabet, SHARED, units
from onset import catalog


def frontier(old,direction):
    exact,_,seeds=catalog(old,direction)
    rules=[(x,y,mask(x,y,page,direction),hit)
           for entries in exact.values() for x,y,page,mode,hit in entries if page==30]
    assert all(min(y)>=128 for _,y,_,_ in rules)
    stack=[]
    for q,(x,y,page,mode,hit) in seeds:
        if mode!=4 or len(y)!=2:
            continue
        assert page in (26,28,29) and not hit and len(x)==len(q)==1
        assert y==x+q and min(q)>=128
        stack.append((q,mask(x,y,page,direction),0))
    counts=Counter()
    # With zero joins, consecutive assignment sets are disjoint.
    while stack:
        q,prev,h=stack.pop()
        counts[h]+=1
        for x,y,current,hit in rules:
            if prev&current:
                continue
            z=q+y
            if len(z)>len(x) and z.startswith(x):
                assert not hit
                stack.append((z[len(x):],current,h+1))
    return counts


def verify():
    old=dict(alphabet())
    assert all(len(w)>1 for c in old if not c.isascii()
               for e,w in units(c).items() if e in (26,28,29))
    total=Counter()
    for direction in (1,-1):
        counts=frontier(old,direction)
        print('Direction',direction,'by shared length',sorted(counts.items()))
        total.update(counts)
    assert total=={0:48,1:1,2:3,3:6,4:5,5:2}
    # Equality on the prefix of the 350-bit H witness.
    from v10_big5 import example
    from cuts import factors
    text,raw=example()
    [(_,chain)]=factors(text,raw,False)
    assert text[:3]=='ط·‘'
    base=[w for w,_ in chain[:3]]
    expanded=[units(text[0])[26],SHARED[text[1]],SHARED[text[2]]]
    assert b''.join(expanded)==raw[:6] and b''.join(base)==raw[:3]
    assert all(len(w)==1 for w in base)
    assignments=[{e for e,v in units(c).items() if v==w}
                 for c,w in zip(text[:3],base,strict=True)]
    assert assignments[0]&assignments[1]=={24} and not set.intersection(*assignments)
    print('65 prefixes checked. Equality at one Byte excess and one join.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
