"""Sharp strict cycle bounds with changing completed lead through four."""
from collections import defaultdict, deque
from fractions import Fraction
from itertools import product

from mappings import HANZI, reversible
from native_limit import table
from native_period import data, follow, graph
from native_tuned import SEED, follow as follow_four, sample
from projection import SET
from source_eci import single

PAGES = (20, 25, 28, 29, 30)
MODES = (8, 13)
DOT = ord('·')


def partition():
    """Separate copying, UTF-8 and growing pages on the strict alphabet."""
    fixed = {e:defaultdict(set) for e in PAGES}
    growing = set()
    utf = []
    for p,c,r,t,e,m,w in table():
        if DOT in (c,t & 65535,t >> 16):
            continue
        assert m in MODES
        if e in fixed:
            assert not p and not r and c and 0<t<=65535
            fixed[e][c,m].add(t)
        elif e==26:
            assert t<=65535 and (c or (p and not t))
            utf.append((p,c,r,t,m))
        else:
            assert not p and not r and c and t>65535
            growing.add(e)
    print('Growing assignments',sorted(growing))
    return fixed,utf


def machine(rules):
    """Determinize a single strand on K,H, then merge equal languages."""
    subsets = [frozenset(c for c,m in rules)]
    ids = {subsets[0]:0}
    table = []
    for s in subsets:
        row = []
        for m in MODES:
            d = frozenset(x for c in s for x in rules.get((c,m),()))
            if d and d not in ids:
                ids[d] = len(subsets)
                subsets.append(d)
            row.append(ids[d] if d else -1)
        table.append(row)
    groups = [0]*len(table)
    while True:
        labels = {}
        updated = []
        for row in table:
            z = tuple(groups[j] if j>=0 else -1 for j in row)
            updated.append(labels.setdefault(z,len(labels)))
        if groups==updated:
            break
        groups = updated
    # Check the quotient sends every edge to its prescribed destination.
    edges = list(labels)
    assert groups[0]==0
    for i,row in enumerate(table):
        assert edges[groups[i]]==tuple(groups[j] if j>=0 else -1 for j in row)
    return edges


def utf_rules(rows):
    # Rebuild the prefix IDs used by native_limit.table, including its dot.
    chars = set(HANZI)|{'·'}|{chr(i) for i in range(65536)
                             if (w:=reversible(chr(i))) and len(w)==2}
    prefixes = [b'']+sorted({c.encode()[:i] for c in chars
                            for i in range(1,len(c.encode()))})
    assert len(prefixes)==369
    def prefix(i):
        p = prefixes[i]
        if not p:
            return 0
        if len(p)==2:
            return 1
        if p[0]>=224:
            return 2
        return 3 if p==b'\xcf' else 4

    def symbol(i):
        if not i:
            return ''
        c = chr(i)
        if c in 'νετρπδ':
            return 'a'
        if c=='σ':
            return 'b'
        if c in '°÷¤':
            return 'c'
        return 'h' if len(c.encode())==2 else 'x'

    rules = defaultdict(set)
    for p,c,r,t,m in rows:
        rules[prefix(p),symbol(c)].add((prefix(r),symbol(t),m))
    assert {a for _,a in rules}==set('abchx')|{''}
    return rules


def maximum(starts,moves,penalty):
    """Maximize local runs minus penalty times unchanged-mode edges."""
    values = {(s,0):0 for s in starts}
    pending = deque(values)
    def edges(k):
        s,old = k
        for v,m in moves(s):
            yield (v,m),1 if m!=old else -penalty
    while pending:
        k = pending.popleft()
        for h,d in edges(k):
            v = values[k]+d
            assert v<=100
            if h not in values or values[h]<v:
                values[h] = v
                pending.append(h)
    for k,v in values.items():
        for h,d in edges(k):
            assert values[h]>=v+d
    return values


def matrix():
    fixed,utf = partition()
    results = defaultdict(list)
    for e,rules in fixed.items():
        graph = machine(rules)
        def moves(q):
            for m,x in zip(MODES,graph[q[0]],strict=True):
                if x>=0:
                    yield q[1:]+(x,),m
        vals = []
        for q in range(1,5):
            for penalty in ((1,) if q<=3 else (3,4)):
                best = maximum([(0,)*q],moves,penalty)
                z = max(best.values())
                results[q,penalty].append(z)
                vals.append(z)
        print('Page, states, local scores',e,len(graph),vals)

    rules = utf_rules(utf)
    def moves_utf(state):
        p,q = state
        for r,t,m in rules.get((p,q[:1]),()):
            yield (r,q[1:]+t),m
    for q in range(1,5):
        for penalty in ((1,) if q<=3 else (3,4)):
            starts = [(0,''.join(z)) for z in product('abchx',repeat=q)]
            best = maximum(starts,moves_utf,penalty)
            end = [max(v for ((p,s),m),v in best.items() if p==0 and len(s)==l)
                   for l in range(q+1)]
            # Include the signed change in completed lead.
            z = max(v+l-q for l,v in enumerate(end))
            results[q,penalty].append(z)
            print('UTF-8 lead, penalty, end scores, charged score',q,penalty,end,z)
    for q in range(1,5):
        for penalty in ((1,) if q<=3 else (3,4)):
            cap = 13 if penalty!=3 else 14
            assert max(results[q,penalty]+[2*q])<=cap
            assert results[q,penalty][-1]<=(8 if q<=3 else 10)
    for limit,H,margin in ((3,13,12),(4,13,8),(4,14,10)):
        first = 2*limit
        last = 8 if limit==3 else 10
        assert 2*H-first-last==margin


def price(loop,A,B):
    n = len(loop)
    pairs = list(zip(loop,loop[1:]+loop[:1]))
    r = sum(u[2]!=v[2] for u,v in pairs)
    e = sum(u[1]!=v[1] for u,v in pairs)
    assert all(u[1]==v[1] or u[2]!=v[2] for u,v in pairs)
    return A*r+13*(n-r),B*r+13*(n-r)+12*e


def ratios():
    words = graph()
    start,three,end = data(78)
    q = follow(start)
    assert len(q)==3 and follow(three,q,True)==q and not follow(end,q)
    parts = sample()
    four = parts['period']
    assert follow_four(parts['start'])==(SEED,4)
    assert follow_four(four,SEED,periodic=True)==(SEED,4)
    assert follow_four(parts['end'],SEED)==('',4)
    assert all((c,w) in words for c,e,m,w in start+three+end+
               parts['start']+four+parts['end'])
    for c,e,m,w in three+four:
        assert {a for a in SET if single(a,w)==c}=={20 if m==8 else 29}
    for limit in (3,4):
        for A,B in ((43,31),(43,29),(41,29)):
            loop = four if limit==4 and A-B==12 else three
            x,y = price(loop,A,B)
            ratio = Fraction(y,x)
            a,b = ratio.numerator,ratio.denominator
            # bY - aX >= -k*r + h*(n-r) + w*e.
            k,h,w = a*A-b*B,13*(b-a),12*b
            # Use only r - (n-r) <= 13e at peak three. At peak four
            # combine r - 4(n-r) <= 13e and r - 3(n-r) <= 14e.
            assert k>0
            if limit==3:
                assert h>=k and w>=13*k
                margin = 12*k
            else:
                z = max(0,4*k-h)
                assert z<=k and w>=13*k+z
                margin = 8*k+2*z
            print('Peak limit, widths A B, sharp ratio, attaining turn',limit,A,B,ratio,x,y)
            print('Per-shift lower bound on',b,'Y minus',a,'X',margin+2*(b-a))
    x,y = price(three,43,31)
    assert Fraction(x-y,len(three))==Fraction(144,13)
    print('Sharp common-width gain through peak four',Fraction(x-y,len(three)))


def check():
    matrix()
    ratios()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
