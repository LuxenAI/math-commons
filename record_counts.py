"""Classify and count Unicode inputs attaining the largest UTF-8 version drop."""
from collections import Counter, defaultdict
from csv import writer
from functools import cache
from itertools import product
from math import comb
from pathlib import Path

from guess import agrees
from mappings import SINGLE, clean, units
from optimize import HEADER, capacity
from utf8_floor import byte_limit

OUT = Path('out/record-counts')


def record(text,declared=False):
    """19-version drop on H under the clean lab model. Return one fitting label."""
    if not 380<=len(text)<=382:
        return None
    if not all(clean(c) and c not in '\ufeff\ufffd' and ord(c)<65536 for c in text):
        return None
    if not 1140<=len(text.encode())<=1146:
        return None
    pages = {20,*SINGLE}
    for c in text:
        pages.intersection_update(units(c))
        if not pages:
            return None
    for e in sorted(pages):
        raw = b''.join(units(c)[e] for c in text)
        if len(raw)<=381:
            return e,raw
        if not declared and e==20 and len(raw)==382 and agrees(raw,-20):
            return 0,raw
    return None


def arithmetic():
    candidates = []
    for e in 'LMQH':
        for old in range(20,41):
            for v in range(1,old-18):
                if 3*byte_limit(v,e)>byte_limit(old-1,e):
                    candidates.append((e,old,v))
    assert candidates==[('H',39,20)]
    print('Possible 19-version drops',candidates)
    assert (capacity(19,'H'),capacity(20,'H'),capacity(38,'H'))==(2728,3080,9136)
    assert byte_limit(39,'H')==1219 and byte_limit(38,'H')==1139
    assert all(HEADER[m][1]==x for m,x in [(4,20),(1,16),(2,15),(8,14),(13,18)])
    assert 3*3080-8*1140==120
    assert 60+3*32-8*4>120
    # One extra data segment after an implicit Byte opening. In the
    # packed case every other character must be a halfwidth singleton.
    allowed = []
    for mode,width,cost in [(1,3,10),(2,2,11)]:
        for n in range(1,7):
            packed = HEADER[mode][1]+(cost*n+width-1)//width
            for half in range(378,383):
                if 3*half+n>=1140 and 20+8*half+packed<=3080:
                    allowed.append((mode,n,half))
    assert allowed==[(1,1,380),(1,3,379),(1,6,378)]
    assert 20+24*378+18+20==9130<=capacity(38,'H')
    print('Packed candidates',allowed)


@cache
def alphabet():
    ordinary = {e:[set(),set()] for e in SINGLE}
    sjis = defaultdict(list)
    for i in range(65536):
        c = chr(i)
        if not clean(c) or c in '\ufeff\ufffd':
            continue
        u = len(c.encode())
        for e,x in units(c).items():
            if e==20:
                sjis[u,len(x)].append(x)
            if e in ordinary and u>1:
                assert len(x)==1
                ordinary[e][u-2].add(c)
    assert {k:len(v) for k,v in sjis.items()}=={
        (1,1):95,(2,2):122,(3,1):63,(3,2):6750}
    half = {x.decode('shift_jis') for x in sjis[3,1]}
    assert all(not half.intersection(v[1]) for v in ordinary.values())
    groups = {e:tuple(map(frozenset,r)) for e,r in ordinary.items() if r[1]}
    return groups,sjis


def ordinary_counts(groups):
    # One entry for each distinct intersection. Combine coincident
    # intersections, including identical effective character tables.
    coeff = Counter()
    for x,y in groups.values():
        change = Counter({(x,y):1})
        for (b,c),m in coeff.items():
            if y & c:
                change[x & b,y & c] -= m
        coeff.update(change)
        coeff = Counter({k:m for k,m in coeff.items() if m})
    print('Single-byte tables',len(groups),'intersection terms',len(coeff))
    answer = Counter()
    for n in (380,381):
        for a,b in product(range(2),range(4)):
            u = 3*n-2*a-b
            if u<1140:
                continue
            slots = comb(n,a)*comb(n-a,b)*95**a
            distinct = sum(m*len(x)**b*len(y)**(n-a-b) for (x,y),m in coeff.items())
            answer[n,u] += slots*distinct
    return answer


def transition(p,word):
    # The pinned guess uses a permissive UTF test. Each continuation
    # may be any high byte. State -1 means the test has failed.
    for x in word:
        if p<0:
            return -1
        if p:
            p = p-1 if x>=128 else -1
        elif x>=128:
            p = -1 if x<192 or x>=248 else 1 if x<224 else 2 if x<240 else 3
    return p


def sjis_counts(words):
    table = {p:[(3-u,k-1,q,n)
                for (u,k),seq in words.items()
                for q,n in Counter(transition(p,w) for w in seq).items()]
             for p in (-1,0,1,2,3)}
    row = Counter({(0,0,0):1})
    explicit,implicit,lost = Counter(),Counter(),Counter()
    for length in range(1,383):
        new = Counter()
        for (deficit,extra,p),count in row.items():
            for d,e,q,n in table[p]:
                if deficit+d<=6 and extra+e<=2 and length+extra+e<=382:
                    new[deficit+d,extra+e,q] += count*n
        row = new
        if length>=380:
            for (d,e,q),n in row.items():
                u = 3*length-d
                if u<1140:
                    continue
                group = explicit if length+e<=381 else lost if q==0 else implicit
                group[length,u] += n
    return explicit,implicit,lost


def verify():
    arithmetic()
    groups,sjis = alphabet()
    one = ordinary_counts(groups)
    explicit,implicit,lost = sjis_counts(sjis)
    assert lost[382,1146]==(32*63)**191
    assert explicit[380,1140]==63**380+380*6750*63**379
    assert implicit[382,1140]==comb(382,3)*95**3*63**379
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'counts.csv').open('w',newline='') as fp:
        w = writer(fp)
        w.writerow(('scalars','utf8_bytes','single_byte_pages','explicit_sjis',
                    'implicit_only_sjis','excluded_by_guess','declared_total','default_total'))
        declared = one+explicit
        total = declared+implicit
        for n,u in sorted(total):
            key = n,u
            w.writerow([n,u,*[str(row[key]) for row in (one,explicit,implicit,lost,declared,total)]])
            print(n,u,'declared digits',len(str(declared[key])) if declared[key] else 0,
                  'default digits',len(str(total[key])))
    assert {n for n,u in total}=={380,381,382}
    assert {n for n,u in declared}=={380,381}
    for label,row in [('declared',declared),('default',total),('guess exclusions',lost)]:
        print(label,'distinct strings',row.total())
    return declared,total,lost


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
