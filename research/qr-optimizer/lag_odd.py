"""Sharp mixed-mode periodic rates for odd q >= 3. See LAG_ODD.md."""
from collections import defaultdict, deque
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

import joint_floor
from joint_floor import whole
from lag_even import costs as even_costs, check_paths
from lag_period import DOT, RING, uniqueness
from mappings import PLAIN, SHARED
from mixed_ratio import PAIR, cells, height, potential
from native_ratio import components
from all_modes import body, neutral_classes
from optimize import HEADER, offers, solve


# Negative length marks an ASCII singleton, independently of its mode.
ASCII = -1


def costs(r,i,j):
    """Ratio Y/X for q = 2r + 1, old band i, paired band j."""
    if r==1 and i>0 and j==0:
        return (664 if i==1 else 688),320
    x,y = even_costs(r,i,j)
    return x+78+6*(i==0),y+78


def catalogue(rows):
    """D marks a scalar in a singleton component. The full graph is recurrent."""
    p = height(rows)
    active = {c for c,d,e,m,n in rows if c!=d}
    groups = defaultdict(set)
    labels = defaultdict(list)
    adjacency = defaultdict(list)
    for c,d,e,m,n in rows:
        adjacency[c].append((d,0,0,0))
    part = {c:tuple(sorted(z)) for z in components(adjacency) for c in z}
    specials = sorted({part[c] for c,d,e,m,n in rows if c!=d and e in (30,28,25)})
    assert len(specials)==5
    for c,d,e,m,n in rows:
        idle = c not in active
        assert idle==(d not in active)==(len(part[c])==1)
        q = (30 if e==30 and c in SHARED else 29) if m==13 else 20 if m==8 else 3 if e==27 else e
        assert m!=13 or c!=DOT or q==30
        high = (c,d,e,m)==('℃','⊥',28,13)
        labels[e,m,n,idle,q,high].append(p[d]-p[c])
        # At lag three retain full character identity only for the
        # five special components. Other edges stay in the relaxation.
        tag = 1+specials.index(part[c]) if part[c] in specials else (0 if idle else 6)
        a,b = (c,d) if 0<tag<6 else ('','')
        groups[tag].add((a,b,(e,m,n,q)))
    neutral = {(e,m,n) for c,d,e,m,n in rows if c==d=='⊥'}
    assert [z for z in rows if z[0]=='⊥' and z[1]!='⊥']==[('⊥','￥',30,13,2)]
    types = sorted((e,m,n,D,max(w),h,q) for (e,m,n,D,q,h),w in labels.items())
    assert len(types)==42 and (30,13,2,False,-1,False,29) in types
    for e,m,n,*_ in neutral_classes():
        q = 3 if e==27 else e
        tag = ' ' if n==1 else ''
        if n==1:
            n = ASCII
        groups[0].add((tag,tag,(e,m,n,q)))
        types.append((e,m,n,True,0,False,q))
    types = sorted(set(types))
    print('Classes',len(types),'special components',list(map(''.join,specials)))
    return types,neutral,groups


def step(u,v,i,j,flag,force=False):
    """Body, mode, assignment, and the narrow isolated-Hanzi deduction."""
    p,m,_,q = u
    e,l,n,k = v
    same = (q,m)==(k,l)
    fresh = int(i==0 and l==13 and k==29 and (not same or force))
    x = body(l,abs(n))+12*(q!=k)+HEADER[l][i]*(not same)
    x += int(fresh and same)-int(flag and not same)
    y = body(l,abs(n))+12*(p!=e)+HEADER[l][j]*((p,m)!=(e,l))
    return x,y,fresh


def transitions(types,neutral,i,j):
    """Each state includes the preceding position's D bit."""
    states = []
    for t in types:
        for flag in range(1+int(i==0 and t[1]==13 and t[6]==29)):
            for prev in range(2):
                states.append(t+(flag,prev))
    h = states.index((28,13,2,False,5,True,29,int(i==0),1))
    l = states.index((30,13,2,False,-1,False,29,int(i==0),1))
    d = states.index((28,4,2,True,0,False,28,0,0))
    links = []
    for a,(e,m,n,D,w,_,q,flag,prev) in enumerate(states):
        for b,(f,o,k,E,z,high,p,t,prior) in enumerate(states):
            if prior!=D:
                continue
            x,y,new = step((e,m,n,q),(f,o,k,p),i,j,flag,D and not E)
            if new!=t:
                continue
            mark = (D and not E and high)-(D and not E and (f,o,k) in neutral)
            links.append((a,b,x,y,w,z,prev,D,E,mark))
    return states,links,h,l,d


def lookahead(g):
    """Split non-ASCII singletons immediately after D=0 by next-cell ASCII."""
    s,links,h,l,d = g
    candidates = [a for a,t in enumerate(s) if t[3] and t[2]!=ASCII and not t[-1]]
    split = {a:len(s)+k for k,a in enumerate(candidates)}
    states = [t+(False,) for t in s]+[s[a]+(True,) for a in candidates]
    out = []
    for a,b,*rest in links:
        if a in split and s[b][2]==ASCII:
            a = split[a]
        out.append((a,b,*rest))
        if b in split:
            out.append((a,split[b],*rest))
    return states,out,h,l,d


def odd_weights(g,r,i,j):
    s,links,h,l,d = g
    X,Y = costs(r,i,j)
    Z = Y*PAIR[i]-26*X
    J = 26*(X-Y)-2*Y*(i==0)
    assert J>0 and 2*r*Z>J
    weights = {}
    for a,b,x,y,w,z,prev,D,E,mark in links:
        long = prev!=D==E
        v = 8*r*(X*y-Y*x)+4*J*((D>E)-r*long)
        # Split the two neighbors of the height term across adjacent links.
        before = D and s[a][2]!=ASCII
        after = E and s[b][2]!=ASCII and not s[b][-1]
        v -= (2*r*Z-J)*(3*z*before+w*after)
        weights[a,b] = v
    C = -weights[h,d]-weights[d,h]
    assert C>0
    return [weights[a,b]+C*mark for a,b,*_,mark in links],C


def large(g,i,j):
    """The three basis coefficients are valid at every r>=3."""
    states,links,h,l,d = g
    def test(values,goal):
        edges = [(a,b,v) for (a,b,*_),v in zip(links,values,strict=True)]
        check_paths(len(states),edges,h,l,goal)
    if j!=0:
        base,c = odd_weights(g,2,i,j)
        test(base,2*c)
    (u,c),(v,e),(w,f) = [odd_weights(g,r,i,j) for r in (3,4,5)]
    assert f-e==e-c>0
    test(u,3*c)
    test([b-a for a,b in zip(u,v)],4*e-3*c)
    test([d-2*b+a for a,b,d in zip(u,v,w)],5*f-8*e+3*c)
    print('Polynomial',i,j,'states',len(states),'arcs',len(links),'C(3)',c,'increment',e-c)


# Twice the nonnegative multiplier on each class maximum height increase.
# All other binary necklaces need only zero weights.
MULTIPLIERS = {
    '00101': ((12949,2428,0,15377,0),(14170,1280,0,16090,0),(13176,2736,0,17280,0)),
    '01011': ((18889,0,10911,0,0),(14493,0,17047,0,0),(14886,0,18306,0,0)),
}


def five(g,neutral,i):
    s,links,h,l,_ = g
    X,Y = costs(2,i,0)
    cells = count = tests = 0
    for mask in product(range(2),repeat=5):
        if mask!=min(mask[a:]+mask[:a] for a in range(5)):
            continue
        key = ''.join(map(str,mask))
        # Split just the two masks that use multipliers by which residues
        # contain ASCII. The other six allow ASCII anywhere in D=1.
        patterns = product(*(range(1+d) for d in mask)) if key in MULTIPLIERS else [()]
        for ascii_at in patterns:
            mu = MULTIPLIERS[key][i] if key in MULTIPLIERS and not any(ascii_at) else (0,)*5
            assert min(mu)>=0
            first = [a for a in range(5) if mask[a-1]>mask[a]]
            nodes = {}
            edges = []
            for k,E in enumerate(mask):
                bit = 1<<first.index(k) if k in first else 0
                for a,b,x,y,w,z,p,D,N,mark in links:
                    if (p,D,N)!=(mask[k-2],mask[k-1],E):
                        continue
                    if ascii_at and (ascii_at[k]!=(s[b][2]==ASCII) or ascii_at[k-1]!=(s[a][2]==ASCII)):
                        continue
                    for mem in range(1<<len(first)):
                        if mem&bit and b!=l and s[b][:3] not in neutral:
                            continue
                        out = (mem&~bit)|(bit if b==h else 0)
                        u = nodes.setdefault((k,a,mem),len(nodes))
                        v = nodes.setdefault(((k+1)%5,b,out),len(nodes))
                        edges.append((u,v,2*(X*y-Y*x)-mu[k]*z))
            potential(len(nodes),edges)
            cells += len(nodes)
            count += len(edges)
            tests += 1
    assert tests==6+4+8
    print('Lag five',i,0,X,Y,'masks',tests,'states',cells,'arcs',count)


def triple_graph(groups,which,i,j):
    """Cycle through three residues with one current character per residue."""
    rows = [sorted(groups[k]) for k in which]
    nodes = {}
    edges = []
    todo = deque()

    def push(key):
        if key not in nodes:
            todo.append(key)
            nodes[key] = len(nodes)
        return nodes[key]

    for c in product(*[sorted({x for x,y,t in items}) for items in rows]):
        for x,y,t in rows[-1]:
            if y==c[-1]:
                for flag in range(1+int(i==0 and t[1]==13 and t[3]==29)):
                    push((0,c,t,flag))
    while todo:
        key = todo.popleft()
        k,c,t,flag = key
        for x,y,z in rows[k]:
            if x!=c[k]:
                continue
            a,b,new = step(t,z,i,j,flag)
            target = ((k+1)%3,c[:k]+(y,)+c[k+1:],z,new)
            edges.append((nodes[key],push(target),a,b))
    return len(nodes),edges


def three(g,groups,i,j):
    X,Y = costs(1,i,j)
    states,links,*_ = g
    for D in (0,1):
        uniform = [(a,b,X*y-Y*x) for a,b,x,y,w,z,p,d,e,m in links if p==d==e==D]
        potential(len(states),uniform)
    size = total = 0
    for a,b in product(range(1,7),range(7)):
        n,edges = triple_graph(groups,(0,a,b),i,j)
        potential(n,[(u,v,X*y-Y*x) for u,v,x,y in edges])
        size += n
        total += len(edges)
    print('Lag three',i,j,X,Y,'mixed cases 42 states',size,'arcs',total)


def sample(r,alternate=False):
    """Return the JS word and its two declared blocks."""
    assert r>=1 and (r==1 or not alternate)
    x,y = PLAIN[DOT],PLAIN['℃']
    big = bytes.fromhex('a150')
    if alternate:
        word = ''.join(DOT+c+DOT for c in RING)
        prefix = b''.join(x+PLAIN[c]+x for c in RING[:-1])
        return word,prefix,[(4,big),(13,y),(4,big)]
    word = ''.join((DOT+c)*r+c for c in RING)
    prefix = b''.join((x+PLAIN[c])*r+PLAIN[c] for c in RING[:-1])+x
    ending = [(13,y)]+[(4,big),(13,y)]*(r-1)
    ending[-1] = (13,2*y)
    return word,prefix,ending


def equality():
    uniqueness()
    big = bytes.fromhex('a150')
    assert {x:labels for x,labels in offers(DOT,True).items()
            if x.startswith(big) or big.startswith(x)}=={big:[(28,4)]}
    driver = Path(joint_floor.__file__).with_suffix('.js')
    for r,alt in [(1,True)]+[(k,False) for k in (1,2,3,4,5,8,20,100)]:
        word,head,tail = sample(r,alt)
        finish = b''.join(x for m,x in tail)
        q = 2*r+1
        assert whole(30,head)+whole(28,finish)==word[q:]+word[:q]
        req = [(13,0,head.hex())]+[(m,28 if m==4 else 0,x.hex()) for m,x in tail]
        _,out = json.loads(check_output(['node',str(driver)],input=json.dumps(req).encode()))
        assert ''.join(out)==word
        xcost,ycost = [],[]
        for i in range(3):
            aligned = solve('€'+word,b'\x80'+head+finish,i)
            xcost.append(aligned.bits-12-HEADER[4][i]-8)
            paired = 24+HEADER[13][i]+13*(len(head)//2)
            paired += sum(HEADER[m][i]+(8*len(x) if m==4 else 13*(len(x)//2)) for m,x in tail)
            ycost.append(paired)
        for i,j in product(range(3),repeat=2):
            if alt==(r==1 and i>0 and j==0):
                assert (xcost[i],ycost[j])==costs(r,i,j)
        print('Construction',q,'alternate' if alt else 'regular',xcost,ycost)


def verify():
    types,neutral,groups = catalogue(cells())
    for i,j in product(range(3),repeat=2):
        g = transitions(types,neutral,i,j)
        large(lookahead(g),i,j)
        if j==0:
            five(g,neutral,i)
        three(g,groups,i,j)
    equality()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
