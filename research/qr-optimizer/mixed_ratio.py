"""Two integer potentials for a sharp mixed-mode bound. See MIXED_RATIO.md."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

from lag_period import DOT, RING, score, uniqueness
from mappings import PLAIN, SHARED
from native_ratio import alphabet, components, graph, price
from optimize import HEADER, offers, solve
from joint_floor import whole

# An ordinary dot and a forced assignment-29 glyph, then five such pairs
# and one alternate dot pair. Y omits the bounded phase changes.
PAIR = (81,86,90)
A = (485,521,543)
B = (187,197,199)


def cells():
    table = alphabet()
    edges = graph(table)
    rows = []
    for component in components(edges):
        for c in sorted(component):
            for d,x,e,m in edges.get(c,()):
                if d not in component:
                    continue
                allowed = table[x][c]
                assert (c==DOT)==(d==DOT)
                if m==4:
                    assert (3 if e==27 else e,m) in allowed and c==d
                elif m==8:
                    assert (20,8) in allowed
                else:
                    assert m==13
                    if c in SHARED:
                        assert (30,13) in allowed
                    if c!=DOT:
                        assert (29,13) in allowed and (29,4) in allowed
                rows.append((c,d,e,m,len(x)))
    assert len(rows)==102643
    return rows


def height(rows):
    """Construct an integer on characters. Only the final checks matter."""
    def bound(c,e,m):
        if e==30:
            return -int(m==13 and c not in SHARED)
        return 2 if m==8 else 5

    p = defaultdict(int)
    for _ in range(20):
        changed = False
        for c,d,e,m,n in rows:
            if p[d] > p[c]+bound(c,e,m):
                p[d] = p[c]+bound(c,e,m)
                changed = True
        if not changed:
            break
    assert all(p[d]-p[c]<=bound(c,e,m) for c,d,e,m,n in rows)
    assert min(p.values())==-5 and max(p.values())==0
    return p


def classes(rows,p):
    # D marks the middle dot in ANY mode. S is a shared non-dot
    # Hanzi, O an ordinary-only Hanzi, N all remaining words.
    charges = defaultdict(list)
    for c,d,e,m,n in rows:
        tag = ('D' if c==DOT else 'N' if m!=13 else 'S' if c in SHARED else 'O')
        charges[e,m,n,tag].append(p[d]-p[c])
    return sorted((*k,max(v)) for k,v in charges.items())


def states(types,i):
    for e,m,n,k,w in types:
        # f=0 outside a non-dot Hanzi run, 1 all shared, 2 still
        # waiting for an ordinary-only cell, 3 already seen one.
        for f in ((1,2,3) if k=='S' else (3,) if k=='O' else (0,)):
            if m==13:
                q = 29 if f>=2 else 30
            elif m==8:
                q = 20
            else:
                q = 3 if e==27 else e
            for b in range(2 if i==0 and m==13 and q==29 else 1):
                yield e,m,n,k,w,f,q,b


def connects(u,v,i):
    _,m,_,_,_,f,q,_ = u
    _,l,_,r,_,h,t,c = v
    if not h and f==2:
        return False
    if h:
        if f==1 and h!=1 or f>=2 and h==1:
            return False
        if r=='S' and h!=1 and h!=(3 if f==3 else 2):
            return False
    return c==int(i==0 and l==13 and t==29 and (q,m)!=(t,l))


def transitions(types,i,j,X,Y,body_price=price):
    labels = list(states(types,i))
    z = Y*PAIR[i]-26*X
    assert z>0
    links = []
    for a,u in enumerate(labels):
        for d,v in enumerate(labels):
            if not connects(u,v,i):
                continue
            p,m,_,k,w,_,q,b = u
            e,r,g,t,s,_,y,_ = v
            x = body_price(r,g)+12*(q!=y)+HEADER[r][i]*((q,m)!=(y,r))
            x -= int(b and (q,m)!=(y,r))
            fresh = body_price(r,g)+12*(p!=e)+HEADER[r][j]*((p,m)!=(e,r))
            correction = z*(s*(k=='D')+w*(t=='D'))
            links.append((a,d,2*(X*fresh-Y*x)-correction))
    return labels,links


def potential(n,links):
    p = [0]*n
    for _ in range(n):
        changed = False
        for a,b,w in links:
            if p[b]>p[a]+w:
                p[b] = p[a]+w
                changed = True
        if not changed:
            break
    assert all(p[b]-p[a]<=w for a,b,w in links)
    return min(p)


def equality():
    uniqueness()
    raw_dot = bytes.fromhex('a150')
    matches = {w:f for w,f in offers(DOT,True).items()
               if w.startswith(raw_dot) or raw_dot.startswith(w)}
    assert matches=={raw_dot:[(28,4)]}
    assert whole(28,raw_dot)==DOT
    assert whole(28,PLAIN['℃'])=='⊥'
    for n in (1,2,3,6,12,32,100):
        text = ''.join((DOT+c)*n for c in RING)
        initial = b''.join((PLAIN[DOT]+PLAIN[c])*n for c in RING[:-1])
        last = (raw_dot+PLAIN[RING[-1]])*n
        assert whole(30,initial)+whole(28,last)==text[2*n:]+text[:2*n]
        # Decode every whole JS segment with the pinned parser.
        req = [(13,0,initial.hex())]+[(4,28,'a150'),(13,0,PLAIN['℃'].hex())]*n
        driver = Path(__file__).with_name('joint_floor.js')
        _,decoded = json.loads(check_output(['node',str(driver)],input=json.dumps(req).encode()))
        assert ''.join(decoded)==text
        costs = []
        for i in range(3):
            old = solve('€'+text,b'\x80'+initial+last,i)
            assert old.bits==A[i]*n+12+HEADER[4][i]+8
            y = 13*10*n+24+HEADER[13][i]+n*(16+HEADER[4][i]+13+HEADER[13][i])
            assert y==B[i]*n+24+HEADER[13][i]
            costs.append((A[i]*n,y))
        print('Lag',2*n,'mixed construction',costs)


def verify():
    rows = cells()
    p = height(rows)
    all_types = classes(rows,p)
    assert len(all_types)==53
    print('Recurring edges',len(rows),'types',len(all_types),'height',min(p.values()),max(p.values()))
    for label in ('all','native dot'):
        types = [v for v in all_types if label=='all' or not (v[3]=='D' and v[1]==4)]
        for i,j in product(range(3),repeat=2):
            x,y = (A[i],B[j]) if label=='all' else (score(2,i)[0],score(2,j)[1])
            states,links = transitions(types,i,j,x,y)
            minimum = potential(len(states),links)
            print(label,i,j,Fraction(y,x),len(states),len(links),minimum)
    equality()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
