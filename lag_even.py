"""Sharp mixed-mode lower bounds for every even lead. See LAG_EVEN.md."""
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

from joint_floor import whole
from lag_period import DOT, RING, score, uniqueness
from mappings import PLAIN
from mixed_ratio import A, B, cells, classes, height, transitions
from native_ratio import price
from optimize import HEADER, offers, solve

X0 = (1,-5,-3)
Y0 = (25,19,21)


def costs(r,i,j):
    assert r>=1
    return A[i]*r+X0[i], B[j]*r+Y0[j]


def bound_types(rows):
    p = height(rows)
    # Separate the single +5 transition from the other Hanzi-28 cases.
    high = [v for v in rows if v[2:4]==(28,13) and p[v[1]]-p[v[0]]==5]
    assert high==[('℃','⊥',28,13,2)]
    types = classes([v for v in rows if v!=high[0]],p)
    assert (28,13,2,'O',3) in types
    types.append((28,13,2,'O',5))
    successor = [v for v in rows if v[0]=='⊥']
    assert [v for v in successor if v[1]!='⊥']==[('⊥','￥',30,13,2)]
    neutral = {(e,m,n) for c,d,e,m,n in successor if c==d}
    assert neutral=={(28,4,2),(26,4,3),(20,4,2),(20,8,2),(29,4,2),(29,13,2)}
    return types,neutral


def check_paths(size,links,h,l,charge):
    """All cycles nonnegative. Every closed walk from h via l costs >= charge."""
    def distances(start):
        dist = [10**8]*size
        dist[start] = 0
        for _ in range(size):
            changed = False
            for u,v,w in links:
                if dist[u]+w<dist[v]:
                    dist[v] = dist[u]+w
                    changed = True
            if not changed:
                break
        # A finite initial label also covers unreachable states.
        # Only the final inequalities and normalization are needed.
        assert dist[start]==0
        assert all(dist[v]-dist[u]<=w for u,v,w in links)
        return dist
    assert distances(h)[l]+distances(l)[h]>=charge


def verify_bound(types,neutral,i,j,body_price=price):
    s,at_two = transitions(types,i,j,*costs(2,i,j),body_price=body_price)
    t,slope = transitions(types,i,j,A[i],B[j],body_price=body_price)
    assert s==t
    h = s.index((28,13,2,'O',5,3,29,int(i==0)))
    l = s.index((30,13,2,'O',-1,3,29,int(i==0)))
    d = s.index((28,4,2,'D',0,0,28,0))
    weights = {(a,b):w for a,b,w in at_two}
    C = -weights[h,d]-weights[d,h]
    assert C>0
    adjusted = []
    for a,b,w in at_two:
        e,m,n,k,_,_,_,_ = s[b]
        # Add C at a marked return. Subtract C at a possible
        # neutral successor. Every real neutral successor is covered.
        if s[a][3]=='D':
            w += C*((b==h)-int(k!='D' and (e,m,n) in neutral))
        adjusted.append((a,b,w))
    check_paths(len(s),adjusted,h,l,2*C)
    check_paths(len(s),slope,h,l,C)
    print(i,j,'lag 4',costs(2,i,j),'per two extra',A[i],B[j],
          'states',len(s),'arcs',len(at_two),'C',C)


def sample(r):
    """Replace the FIRST Big5 dot of the last phase by native Hanzi."""
    assert r>=1
    text = ''.join((DOT+c)*r for c in RING)
    x = PLAIN[DOT]
    y = PLAIN['℃']
    head = b''.join((x+PLAIN[c])*r for c in RING[:-1])+x
    end = y+(bytes.fromhex('a150')+y)*(r-1)
    return text,head,end


def verify_example():
    uniqueness()
    word = bytes.fromhex('a150')
    assert {x:labels for x,labels in offers(DOT,True).items()
            if x.startswith(word) or word.startswith(x)}=={word:[(28,4)]}
    assert whole(28,word)==DOT and whole(28,PLAIN['℃'])=='⊥'
    driver = Path(__file__).with_name('joint_floor.js')
    for r in (1,2,3,4,5,6,8,10,21,32,100):
        text,start,finish = sample(r)
        assert whole(30,start)+whole(28,finish)==text[2*r:]+text[:2*r]
        js = [(13,0,start.hex()),(13,0,'a1e6')]+[(4,28,'a150'),(13,0,'a1e6')]*(r-1)
        _,out = json.loads(check_output(['node',str(driver)],input=json.dumps(js).encode()))
        assert ''.join(out)==text
        triples = []
        for i in range(3):
            x,y = costs(r,i,i)
            h = HEADER[13][i]
            assert solve('€'+text,b'\x80'+start+finish,i).bits==x+8+12+HEADER[4][i]
            assert y==13*(10*r+2)+24+2*h+(r-1)*(29+h+HEADER[4][i])
            assert costs(1,i,i)==score(2,i)
            triples.append((x,y))
        print('Lag',2*r,'aligned and paired by width',triples,flush=True)


def verify():
    types,neutral = bound_types(cells())
    for i,j in product(range(3),repeat=2):
        verify_bound(types,neutral,i,j)
    verify_example()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
