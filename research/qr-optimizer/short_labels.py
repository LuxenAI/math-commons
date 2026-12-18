"""Short retained label sequences. Edge checks include strict crossings."""
from collections import defaultdict
from larger import TMP, tables


def check(path, reverse):
    steps = defaultdict(set)
    first, last = defaultdict(set), defaultdict(set)
    cheap = set()
    for row in path.read_text().splitlines():
        raw,new,page,mode,mask,hit = row.split()
        label = int(page), int(mode)
        p,m = label
        if not p and not reverse:
            continue
        x,y = bytes.fromhex(raw),bytes.fromhex(new)
        if reverse:
            x,y = x[::-1],y[::-1]
        steps[label].add((x,y))
        # Start with either alignment or a sign change. Similarly at exit.
        for i in range(len(y)-len(x)):
            if y[i:i+len(x)]==x:
                first[label].add(y[i+len(x):])
                assert not int(hit)
        for i in range(1,len(x)-len(y)+1):
            if x[i:i+len(y)]==y:
                eligible=len(x)==2 and (
                    bool(int(mask)&(1<<20)) or (bool(int(mask)&(1<<29))
                    and (0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa)))
                d=len(x)-1-eligible
                assert reverse or d>=1
                if d<=1:
                    assert (3<=p<=18 or 21<=p<=24 or (reverse and p==0)) and m==4
                    cheap.add(label)
                last[label].add(x[:i])
                assert not int(hit)
        if p==29:
            assert len(y)==2
    S = (30,13)
    assert S not in last
    if reverse:
        assert set(first)=={(26,4)} and last[0,4]=={b'\x83'}
        # No prior unmarked word. S or 29 immediately before the
        # unmarked label also cannot leave this queue.
        assert all(y[-1]!=0x83 for (p,m),rules in steps.items()
                   if p in (0,29,30) for x,y in rules)
    else:
        assert set(first)=={(26,4),(28,4),(29,4),(29,13),S}
        assert first[S]=={b'\xae',b'\xb1'}
        assert not any(x.startswith(q) for q in first[S] for x,y in steps[S])
    # Undo both Byte and native words on 29, including arbitrary ASCII.
    # In scan order an inverse step has q+y=x+r, so q is x+r minus y.
    pending = last[29,4] | last[29,13]
    found = set()
    while pending:
        r = pending.pop()
        if r in found:
            continue
        found.add(r)
        assert r[-1]>=128
        for x,y in steps[29,4] | steps[29,13]:
            z = x+r
            if len(z)>len(y) and z.endswith(y):
                pending.add(z[:-len(y)])
    assert found==({b'\x82'} if reverse else {b'\xe4',b'\xd1'})
    assert all(0xa4 not in q for q in found)

    def code(label):
        p,m = label
        if p==20:
            return 'K' if m==8 else 'B'
        if p==29:
            return 'H' if m==13 else 'G'
        return {0:'U',26:'F',28:'T',30:'S'}.get(p,'C')

    shapes = defaultdict(set)
    def grow(labels,cost):
        here = labels[-1]
        # A start in S cannot itself contain the dot, nor can an ending.
        if here in last and S in labels[1:-1]:
            shape = ''.join(map(code,labels))
            tail = shape.rsplit('S',1)[1]
            if not set(tail)<={'G','H'} and not shape.endswith(('SU','HU','GU')):
                shapes[cost].add(shape)
        if not here[0] or cost+12>120:
            return
        for label in steps:
            if label!=here:
                p,m = label
                price = cost+(16 if m==13 else 12)+12*int(p!=here[0] and p!=0)
                if price<=120:
                    grow(labels+[label],price)
    for label in first:
        grow([label],28 if label[1]==13 else 24)
    print('reverse' if reverse else 'forward',{j:sorted(v) for j,v in sorted(shapes.items()) if j<=96 or j==108})
    assert not shapes[84] and not shapes[96]
    assert shapes[76] == ({"FSB","FSK","FSC"} if reverse else
                          {a+"S"+b for a in "FGT" for b in "BC"})
    assert {code(label) for label in cheap} == ({'C','U'} if reverse else {'C'})
    one={a for a in shapes[100] if a.endswith('C') and not a.endswith('SC')}
    assert one and all(len(a)==4 and a[1]=='S' and a[2] in 'BGCTFK' for a in one)
    assert {a for a in shapes[100] if a.endswith('U')} == (
        {'FSBKU','FSKBU'} if reverse else set())
    if reverse:
        # A reverse prefix is known up to, but not including, the marked S.
        for width in (104, 116):
            prefixes=set()
            for z in shapes[width]:
                assert z.count('S')==1
                head,tail=z.split('S')
                if head in ('FGH','FHG'):
                    assert tail in ('B','C','K')
                prefixes.add(head)
            assert prefixes==({'F','FH'} if width==104 else {'F','FH','FGH','FHG'})
            print('Reverse',width,'prefixes',sorted(prefixes))
        assert not shapes[80] and not shapes[92]
        assert shapes[104] == {
            'FHSB','FHSC','FHSK','FSBH','FSCH','FSFH',
            'FSHB','FSHC','FSHK','FSKH','FSTH'}
        cheap104 = {a for a in shapes[104] if a[-1] in {'C','U'}}
        assert cheap104 == {'FHSC', 'FSHC'}
        print('Reverse 104 through one d before the pair test', sorted(cheap104))
        assert {a for a in shapes[104] if a.startswith('FSC')} == {'FSCH'}
        assert {a.split('S')[1] for a in shapes[100] if a[1]!='S'} == {'K','B','C'}
        assert {a.split('S')[1] for a in shapes[112] if a[1]!='S'} == {
            'K','B','C','KB','BK','BU','KU','CU','FU','TU'}
        assert not shapes[108] and not shapes[120]
        assert shapes[88]=={"FSKB","FSBU","FSKU","FSCU","FSTU","FSFU","FSBK"}
    else:
        zero={z for z in shapes[120] if not set(z)&set('FGT')}
        assert zero=={'HSBKH','HSKBH','HSHKB','SHSKB'}
        print('Forward 120 with zero excess Byte bytes',sorted(zero))
        short={z for z in shapes[116] if z.endswith('C') and not z.endswith('SC')
               and sum(c in 'FGT' for c in z)<=1}
        assert short == {'GHSBC','GHSCC','GHSKC','HGSBC','HGSCC','HGSKC','HSBKC','HSKBC'}
        one116={z for z in shapes[116] if z.endswith('C') and not z.endswith('SC')
                and sum(c in 'FGT' for c in z)<=2}
        assert len(one116)==20 and all(z.count('S')==1 for z in one116)
        assert {z for z in one116 if set(z.split('S')[0])-set('GH')} == {
            'FSGHC','FSHGC','TSGHC','TSHGC'}
        print('At 116 with one d and two t,',len(one116),'indirect C exits')
        # Remove direct suffixes B and C, then require K.
        via_k={a for a in shapes[100] if len(a.split("S")[-1])>=2 and "K" in a}
        assert via_k == {a+b for a in "FGT" for b in ("SKC","SKG","SBKB")}
        assert all(a[0] in "FGT" and a[1]=="S" for a in shapes[100]
                   if len(a.split("S")[-1])>=2)
        assert {a for a in shapes[112] if a.endswith('C')} == {
            p+tail for p in 'FGT' for tail in ('SBKC','SKBC','BKSC','KBSC')}
        assert all(a[0] in 'HS' for a in shapes[108])
        assert all(a[0] in 'FGT' and a.count('S')==1 and 'H' not in a
                   for a in shapes[112])
        assert {a[1:] for a in shapes[112] if a[1]!='S' and not a.endswith('SKB')} == {
            'BKSC','KBSC','BKSB','KBSB'}
        assert shapes[80]=={'HSB','HSC'}
        assert shapes[88]=={'FSKB','GSKB','TSKB'}
        assert shapes[92]=={'GHSB','GHSC','HGSB','HGSC','HSKB'}
    return shapes


def unmarked(path,cap=14):
    """Reverse terminal on implicit Latin-1, allowing any multibyte-assignment predecessor."""
    moves = defaultdict(set)
    with path.open() as source:
        for row in source:
            a,b,p,m,label,_ = row.split()
            p,mask = int(p),int(label)
            if p not in (20,26,28,29):
                continue
            x,y = bytes.fromhex(a),bytes.fromhex(b)
            native = 0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa
            h = len(x)==2 and native and bool(mask&(1<<29))
            k = len(x)==2 and bool(mask&(1<<20))
            d = len(x)-1-h-k
            assert d>=0
            moves[p,y[0]].add((x,y,d))
    for p in (20,26,28,29):
        todo = [(0,b'\x83')]
        best = {}
        while todo:
            d,q = todo.pop()
            if d>=best.get(q,cap+1):
                continue
            best[q] = d
            assert b'\xa1\xa4' not in q
            if q[0]<128:
                todo.append((d,q[1:]+q[:1]))
            for x,y,c in moves[p,q[0]]:
                z = q+x
                if d+c<=cap and len(z)>len(y) and z.startswith(y):
                    todo.append((d+c,z[len(y):]))
        assert len(best)==(16706 if p==20 else 1)
        print('unmarked predecessor',p,len(best))



def leading_29(path):
    # One omitted 12-bit opening may put an implicit Latin-1 run or
    # more 29 pairs before ordinary Hanzi. See ENDPOINTS.md.
    departures = {0:set(), 29:set()}
    incoming = set()
    for row in path.read_text().splitlines():
        a,b,p,_,_,_ = row.split()
        if p not in ('0','29'):
            continue
        x,y = bytes.fromhex(a),bytes.fromhex(b)
        p = int(p)
        assert len(y) == (1 if p==0 else 2)
        incoming.add(y[0])
        if x != y and x.startswith(y):
            departures[p].add(x[len(y):])
    assert departures == {0:{bytes([0x83])}, 29:{bytes([0x82])}}
    assert not incoming & {0x82,0x83}
    print('Leading 29 and implicit base departures cannot continue')


def short_suffixes():
    """Enumerate forward labels near the last change. See ORDERS116.md."""
    page=dict(B=20,K=20,H=29,G=29,S=30,F=26,T=28,C=22)

    def paths(w, price):
        last=w[-1]
        if last in 'BCGH':
            yield w,price
        for ch in page:
            if ch==last and ch!='C':
                continue
            step=(16 if ch in 'HS' else 12)+12*(page[last]!=page[ch] or ch=='C')
            if price+step<=72:
                yield from paths(w+ch,price+step)

    near=set()
    for start in page:
        for path,price in paths(start,0):
            if price==12:
                assert path[-1]!='C'
            if price==24 and start in 'BGFTC' and set(path[1:]) & set('KHS'):
                assert path=='BKB'
            if 'S' not in path:
                continue
            extra=price-(24 if start=='S' else 52)
            if extra not in (12,16,20):
                continue
            assert path.count('S')==1
            tail=path.split('S')[1]
            # A suffix confined to 20 costs at least 20 d. A suffix
            # confined to 29 cannot consume the A4 of the dot.
            if set(tail)<=set('BK') or set(tail)<=set('GH'):
                continue
            near.add((extra,path))
    assert near=={(12,'BKSC'),(12,'KBSC'),(12,'HGSC'),(16,'GHSC')}
    print('Short forward changes',sorted(near))


def end_bytes(path):
    """Physical-order roots of the reverse 104-bit layouts. See SHORT_LABELS.md."""
    roots = defaultdict(set)
    on_82 = set()
    on_af = set()
    for line in path.read_text().splitlines():
        a, b, page, mode, mask, _ = line.split()
        p, m, v = int(page), int(mode), int(mask)
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        native = len(x) == 2 and (v & (1 << 20) or
                                   v & (1 << 29) and (161 <= x[0] <= 164 or 176 <= x[0] <= 250))
        d = len(x)-1-int(bool(native))
        if p in (20, 29):
            if x.startswith(y) and len(x) > len(y):
                roots[p, m].add((x.hex(), y.hex(), d))
            if p == 20:
                assert not (len(y) > len(x) and y.startswith(x))
                if y.startswith(b'\xaf') and d <= 1:
                    on_af.add((x, y))
            elif m == 13:
                assert y[0] not in (0xaf, 0x82)
        if d <= 1 and p:
            if p in (20, 26, 28):
                assert len(x) <= len(y)
            elif len(y) == 1 and y == b'\x82':
                on_82.add((p, x))
    assert roots[20, 4] == roots[20, 8] == {('e9acaf','e9ac',2)}
    assert roots[29, 13] == {('e7bc82','e7bc',2)}
    assert on_af == {(b'\xaf', b'\xaf')}
    assert on_82 == {(p, b'\x82') for p in (21, 22, 23, 24)}
    print('Reverse non-C terminals at 104 through three d, AF and 82 cannot reach S')


def verify():
    short_suffixes()
    TMP.mkdir(exist_ok=True)
    path=TMP/'short-label-transitions.txt'
    tables(path)
    for rev in (False,True):
        check(path,rev)
    unmarked(path)
    end_bytes(path)
    leading_29(path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
