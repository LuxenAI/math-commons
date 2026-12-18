"""Extend the cyclic bounds to all five data modes and UTF-8 supplementary scalars."""
from itertools import product

from joint_floor import whole
from lag_even import bound_types, verify_bound
from lag_period import score
from mixed_ratio import A, B, cells, classes, height, potential, transitions
from native_ratio import A as ONE_X, B as ONE_Y, price
from optimize import HEADER, offers
from projection import SET


def body(mode,n):
    # Copy each packed segment and its true length. Its rounding and
    # extra payload bits have positive weight, so only charge the floor.
    return {1:3,2:5}.get(mode,price(mode,n))


def neutral_classes():
    for b in range(32,127):
        x = bytes([b])
        c = chr(b)
        choices = offers(c,True)
        assert set(choices)=={x}
        for e in SET:
            assert whole(e,x) in (c,'\ufffd')
            if e not in (2,25,30):
                assert (3 if e==27 else e,4) in choices[x]
    # Include even unsupported ASCII assignments on the two packed modes.
    extra = {(e,m,1,'N',0) for e in SET for m in (1,2,4)
             if m!=4 or e not in (2,25,30)}
    extra.add((26,4,4,'N',0))
    for c in ('📷','𠮷','𝟜',chr(0x10000),chr(0xefffd)):
        x = c.encode('utf8')
        assert len(x)==4 and set(offers(c,True))=={x}
        assert whole(26,x)==c
        assert {e for e in SET if len(whole(e,x))==1 and whole(e,x)!='\ufffd'}=={26}
    return extra


def verify():
    extra = neutral_classes()
    rows = cells()
    # Existing catalogue only contains non-ASCII BMP vertices. The
    # additional words cannot participate in a nontrivial orbit.
    t,neutral = bound_types(rows)
    t = sorted(set(t)|extra)
    general = sorted(set(classes(rows,height(rows)))|extra)
    print('Extra labels',len(extra),'mixed types',len(general),'even types',len(t))
    for i,j in product(range(3),repeat=2):
        # The original singleton-component argument includes these
        # additional modes, including the smaller packed increments.
        for m in HEADER:
            b = body(m,1)
            for x,y in ((ONE_X[i],ONE_Y[j]),(score(2,i)[0],score(2,j)[1])):
                assert x>y and x*(b+HEADER[m][j])>y*(b+HEADER[m][i])
        for restriction in ('all','native dot','no dot'):
            x,y = (A[i],B[j]) if restriction=='all' else (score(2,i)[0],score(2,j)[1])
            types = [v for v in general if v[3]!='D' or restriction=='all'
                     or (restriction=='native dot' and v[1]!=4)]
            labels,links = transitions(types,i,j,x,y,body_price=body)
            margin = int(restriction=='no dot')
            p = potential(len(labels),[(u,v,w-margin) for u,v,w in links])
            print(i,j,restriction,len(labels),len(links),p,flush=True)
        verify_bound(t,neutral,i,j,body_price=body)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
