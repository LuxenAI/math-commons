"""Check the 112- and 116-bit retained header cases in HS_PRICE.md."""
from collections import defaultdict

from larger import TMP, tables


CELLS = 24
HALFWIDTH = 3


def layouts():
    # Only the indicated modes can occur at t=0. A change between two
    # different singleton assignments is represented by C followed by C.
    labels = {'S': (30,16), 'H': (29,16), 'K': (20,12),
              'B': (20,12), 'C': (22,12)}
    only_hanzi, two, three = set(), set(), set()

    def grow(word, cost):
        here = word[-1]
        if cost in (100,124) and here in 'BCH' and 'S' in word[1:-1]:
            raise AssertionError(word)
        if cost == 112 and here in 'BCH' and 'S' in word[1:-1]:
            only_hanzi.add(word)
        if cost == 116 and here in 'BCH' and 'S' in word[1:-1]:
            assert word.count('S') + word.count('H') == 2
            tail = word.rsplit('S',1)[1]
            if tail == 'C':
                three.add(word)
            elif not set(tail) <= {'B','K'}:
                two.add(word)
        if cost + 12 <= 124:
            for label,(page,amount) in labels.items():
                if label != here or label == 'C':
                    change = page != labels[here][0] or label == 'C'
                    grow(word+label, cost+amount+12*change)

    grow('H',28)
    grow('S',28)
    assert only_hanzi == {'SHSH'}
    assert two == {'HSBKC','HSKBC','HSCKB'}
    assert three == {'HBKSC','HKBSC','SBKSC','SKBSC'}
    print('After the direct-exit tests', sorted(two), 'and at d=3', sorted(three))


def catalogue(path):
    rules = defaultdict(set)
    starts = set()
    reverse_starts = set()
    ends = set()
    with path.open() as rows:
        for row in rows:
            a,b,page,mode,label,dot = row.split()
            x,y = bytes.fromhex(a),bytes.fromhex(b)
            p,mode,mask = int(page),int(mode),int(label)
            native = 0xa1 <= x[0] <= 0xa4 or 0xb0 <= x[0] <= 0xfa
            h = len(x)==2 and native and bool(mask & (1<<29))
            k = len(x)==2 and bool(mask & (1<<20))
            d = len(x)-1-h-k
            if p==29 and mode==4 and not d:
                assert len(y)==2 and min(y)>=128 and len(x)<=2 and not int(dot)
                if len(x)==1 and y.startswith(x):
                    assert y[1:] in (b'\xa6',b'\xae',b'\xb1')
                rules['G',x].add((y,1,0))
            if mode==4 and len(y)>1:
                continue
            for i in range(len(y)-len(x)):
                if y[::-1][i:i+len(x)]==x[::-1]:
                    reverse_starts.add((p,mode))
                if y[i:i+len(x)]==x:
                    assert mode==13 and not int(dot) and d==0
                    q = y[i+len(x):]
                    assert p==29 or q in (b'\xae',b'\xb1')
                    starts.add(q)
            if not p:
                continue
            for i in range(1,len(x)-len(y)+1):
                if x[i:i+len(y)]==y:
                    assert d>=1
                    ends.add('H' if p==29 else 'B' if p==20 else 'C')
                    assert mode==4 or (p,mode)==(29,13)
            if mode==4:
                assert 3<=p<=24 and len(y)==1
                if p==20:
                    assert 0xa1<=y[0]<=0xdf
                    assert (not d and x==y) or (d==2 and len(x)==3 and mask==(1<<26))
                continue
            kind = {(30,13):'S',(29,13):'H',(20,8):'K'}[p,mode]
            assert len(y)==2 and 1<=len(x)<=3 and 0<=d<=2
            if kind!='K':
                assert min(y)>=128
            if int(dot):
                assert kind=='S' and (0xb7 in x or min(x)<128)
                assert d or x==b'\xb7'
            rules[kind,x].add((y,d,int(dot)))
    assert not reverse_starts and ends=={'B','C','H'}
    assert starts=={b'\xa6',b'\xae',b'\xb1'}
    for q in starts:
        # A start in S leaves AE or B1 and admits no S continuation.
        if q!=b'\xa6':
            assert all(not x.startswith(q) for mode,x in rules if mode=='S')
    return starts,rules


def last_hanzi(rules):
    # The shared dot leaves A1 A4. S cannot consume A4, even
    # after the preceding A1 is removed from the front.
    pending = set()
    ordinary = []
    for (kind,x),options in rules.items():
        if kind=='S':
            assert not x.startswith(b'\xa4') and b'\xa1\xa4' not in x
            for y,_,hit in options:
                if hit:
                    assert y==b'\xa1\xa4' and len(x)<=2 and x[-1]!=0xa1
        if kind=='H':
            for y,_,_ in options:
                ordinary.append((x,y))
                for i in range(1,len(x)-len(y)+1):
                    if x[i:i+len(y)]==y:
                        pending.add(x[:i])
    assert pending=={b'\xe4'}
    seen = set()
    while pending:
        r = pending.pop()
        if r in seen:
            continue
        seen.add(r)
        assert 0xa4 not in r and r[-1]>=128
        for x,y in ordinary:
            z = x+r
            if len(z)>len(y) and z.endswith(y):
                pending.add(z[:-len(y)])
    assert seen=={b'\xe4',b'\xd1'}
    print('SHSH terminal residuals', sorted(q.hex() for q in seen))


def check(starts,rules,mixed,one_g=False,free_g=False,ascii_rotations=False):
    # P and Q denote K before and after B. B is a single block of
    # unchanged halfwidth words. The initial H also relaxes a start in S.
    phases = {'H':'HPQ','P':'PS','Q':'QS','S':'S'} if mixed else {'H':'HS','S':'S'}
    limit = 1 if one_g else 0 if mixed else 2
    words = CELLS + int(one_g)
    if free_g:
        assert not mixed and not one_g
        limit,words=0,18
    moves = defaultdict(set)
    for (source,x),options in rules.items():
        if source=='G' and not (one_g or free_g):
            continue
        # In the one-G check, count the G words as ordinary Hanzi
        # with a unit charge. All other words must have zero d.
        kind='H' if source=='G' else source
        for y,d,hit in options:
            if free_g and source=='G':
                # The G catalogue contains exactly the zero-d choices.
                d=0
            if one_g and source!='G' and d:
                continue
            if d>limit:
                continue
            moves[kind,x].add((y,d,hit))
            if len(x)>=2 and x[-1]==y[0]:
                # Only one byte of y can be borrowed without ending.
                moves[kind,x[:-1],'borrow'].add((y[1:],d,hit))

    def successors(q,kind):
        for i in range(1,min(len(q),3)+1):
            for y,d,hit in moves.get((kind,q[:i]),()):
                yield q[i:]+y,d,hit
        if len(q)<3:
            yield from moves.get((kind,q,'borrow'),())

    low = bytes(range(128))
    assert not ascii_rotations or (mixed and not one_g and not free_g)

    def rotations(q):
        yield q
        if ascii_rotations:
            for _ in range(len(q)):
                if q[0]>=128:
                    break
                q=q[1:]+q[:1]
                yield q

    frontier = {(q,'H'):0 for q in starts}
    best = frontier.copy()
    for used in range(1,words):
        nxt = {}
        for (q,phase),paid in frontier.items():
            room = 2*(words-used) + int(limit-paid>=2)
            if mixed and phase in 'HP':
                room += HALFWIDTH
            # ASCII may rotate any number of low bytes before the next
            # word. High bytes still have to be consumed in FIFO order.
            high = q.translate(None,low) if ascii_rotations else q
            if len(high)>=room and 0xb7 not in high[:room]:
                continue
            for target in phases[phase]:
                rotate = phase+target in ('HQ','PS')
                kind = 'K' if target in 'PQ' else target
                r = q
                for _ in range(HALFWIDTH if rotate else 1):
                    if rotate:
                        if ascii_rotations and r[0]<128:
                            # To take the next halfwidth word we must pass
                            # all leading low bytes and no high ones.
                            r=next((z for z in rotations(r) if z[0]>=128),None)
                            if r is None:
                                break
                        if not 0xa1<=r[0]<=0xdf:
                            break
                        r = r[1:]+r[:1]
                    for rotated in rotations(r):
                        for z,d,hit in successors(rotated,kind):
                            cost = paid+d
                            if cost<=limit:
                                assert not hit
                                if cost<best.get((z,target),limit+1):
                                    best[z,target]=nxt[z,target]=cost
        frontier = nxt
    if free_g:
        assert len(best)==179200
        print('Arbitrary G, H then S, through 18 cells at zero d',len(best),'keys, no dot')
        return
    if one_g:
        assert len(best)==183394
        print('H and up to one G before S',len(best),'keys, no dot')
        return
    if ascii_rotations:
        assert len(best)==1542459
        print('With K, B and arbitrary ASCII',len(best),'keys, no dot')
        return
    assert len(best)==(636904 if mixed else 122222)
    print('With K and B' if mixed else 'H to S', len(best), 'keys, no dot')


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'hs-transitions.txt'
    tables(path)
    layouts()
    starts,rules = catalogue(path)
    last_hanzi(rules)
    check(starts,rules,False)
    check(starts,rules,True)
    check(starts,rules,True,ascii_rotations=True)
    check(starts,rules,False,one_g=True)
    check(starts,rules,False,free_g=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

