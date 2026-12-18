"""Check all scalar boundaries, exact prices and sharp Hanzi area bounds."""
from collections import Counter, defaultdict
from csv import writer
from fractions import Fraction
from pathlib import Path

from core_floor import js
from hanzi import plans, encode
from mappings import HANZI, PLAIN, SHARED, clean
from optimize import band_of, capacity
from projection import SET
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'hanzi'
BEST = {'L':(261,262),'M':(201,204),'Q':(144,148),'H':(204,208)}
FORTY = {'L':(500,525),'M':(394,410),'Q':(282,296),'H':(218,226)}
SAMPLES = [('name','达·芬奇','H'),('city','中国·北京','Q'),('wish','一路平安','H')]
for level,(lo,_) in [*BEST.items(),*FORTY.items()]:
    SAMPLES.append((f'{level}-{lo}',('·汉'*lo)[:lo],level))


def alphabet():
    # Enumerate both raw rows and legal decoded scalars, including the
    # rows the two reader implementations unpack differently.
    cells = [bytes([i,j]) for i in (*range(161,171),*range(176,251)) for j in range(161,255)]
    native = {(c,w) for (_,_,w),c in js([(13,0,w) for w in cells])
              if c and len(c)==1 and clean(c) and c!='\ufffd' and c==single(32,w)}
    assert native==set(PLAIN.items()) and len(native)==7117
    # Neither a JS Byte nor a JS Kanji shortcut is assumed from the C++ table.
    kanji = dict(js([(8,0,w) for w in PLAIN.values()]))
    byte = dict(js([(4,29,w) for w in PLAIN.values()]))
    assert all(kanji[8,0,w]!=c and byte[4,29,w]==c for c,w in native)
    assert all(c is None for _,c in js([(4,30,w) for w in PLAIN.values()]))
    by_page = defaultdict(set)
    for c,w in native:
        assert len(c)==1 and all(161<=b<=254 for b in w)
        pages = tuple(sorted(e for e in SET if single(e,w)==c))
        by_page[pages].add(c)
        assert (29 in pages)==(HANZI.get(c)==w)
        assert (30 in pages)==(SHARED.get(c)==w)
    counts = {k:len(v) for k,v in by_page.items()}
    assert counts=={(29,):6991,(30,):1,(29,30):113,():12}
    assert by_page[30,]=={'·'} and by_page[()]==set('—ⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ€')
    print('Shared native cells',len(native),'effective declared readings',sorted(counts.items()))


def reverse():
    # Spellings at arbitrary offsets. This includes the no-ECI native
    # decoder and all possible C++ guesses, independent of JS modes.
    choices = defaultdict(set)
    for a in range(161,255):
        w = bytes([a])
        for e in SET|{32}:
            choices[single(e,w)].add(w)
        for b in range(161,255):
            w = bytes([a,b])
            for e in (20,25,26,28,29,30,32):
                choices[single(e,w)].add(w)
    for c in PLAIN:
        w = c.encode()
        if all(161<=b<=254 for b in w):
            assert single(26,w)==c
            choices[c].add(w)

    # p is the extra raw prefix on the competing reading of a common
    # text suffix. No step can create a prefix on the other side.
    todo = [b'']
    arcs = set()
    for p in todo:
        for c,x in PLAIN.items():
            for y in choices[c]:
                z = y+p
                assert not (len(z)<2 and x.endswith(z))
                if not z.endswith(x):
                    continue
                r = z[:-2]
                if not p and not r:
                    continue
                assert r and len(r)<=1
                arcs.add((p.hex(),c,x.hex(),y.hex(),r.hex()))
                if r not in todo:
                    todo.append(r)
    assert set(todo)=={b'',b'\xe4',b'\xd1'}
    print('Reverse boundary graph',len(todo),'states and no nontrivial return')
    for arc in sorted(arcs):
        print(arc)


def version(prices,e):
    return next((v for v in range(1,41) if prices[band_of(v)]<=capacity(v,e)),41)


def fraction(v,u):
    return Fraction((17+4*u)**2,(17+4*v)**2)


def ceiling():
    catalog = []
    # Include lengths after the worst-case declared plan stops fitting.
    # A competing declaration that does fit is then bounded by version 40.
    for e in 'LMQH':
        rows = []
        n = 0
        while True:
            n += 1
            low = (13*n+16,13*n+18,13*n+20)
            u = version(low,e)
            if u>40:
                break
            # Each of n-k additional cells can spoil at most one of
            # the floor(k/2) singleton discounts in k alternating runs.
            d = (41*n-n//2,43*n,45*n)
            assert all(13*n+28*k-max(0,k//2-(n-k))<=d[0] for k in range(1,n+1))
            v = min(40,version(d,e))
            rows.append((fraction(v,u),v-u,n,v,u))
            catalog.append((e,n,u,v,low[band_of(u)],d[band_of(v)],int(version(d,e)<=40)))
        area = min(x[0] for x in rows)
        assert max(x[1] for x in rows)==20
        lo,hi = BEST[e]
        assert [x[2] for x in rows if x[0]==area]==list(range(lo,hi+1))
        assert area==(Fraction(8649,29929) if e=='H' else Fraction(529,1849))
        spans = [k for k in range(1,n) if version((41*k-k//2,43*k,45*k),e)==40
                 and version((13*k+16,13*k+18,13*k+20),e)==20]
        assert (spans[0],spans[-1])==FORTY[e] and spans==list(range(spans[0],spans[-1]+1))
        print(e,'up to',n-1,'cells, best fraction',area,'lengths',lo,hi,'40 to 20',FORTY[e])
    with (OUT/'ceilings.csv').open('w',encoding='utf8',newline='') as file:
        sheet = writer(file,lineterminator='\n')
        sheet.writerow(['level','scalars','automatic_version','declared_version_ceiling',
                        'automatic_bits','alternating_bits_at_ceiling','alternation_fits'])
        sheet.writerows(catalog)


def equality():
    # Count all texts, including flexible characters, once per correction
    # level. State 0 records a prefix made entirely of flexible cells.
    dist = {(0,0):1}
    rows = []
    for n in range(1,263):
        nxt = Counter()
        for (last,k),count in dist.items():
            nxt[last,k] += 113*count
            nxt[29,k+int(last!=29)] += 6991*count
            nxt[30,k+int(last!=30)] += count
        dist = nxt
        assert sum(dist.values())==7105**n
        for e,(lo,hi) in BEST.items():
            if not lo<=n<=hi:
                continue
            v,u = (39,19) if e=='H' else (28,13)
            assert version((13*n+16,13*n+18,13*n+20),e)==u
            kmin = (capacity(v-1,e)-13*n)//32+1
            assert 13*n+32*kmin>capacity(v-1,e) and 45*n<=capacity(v,e)
            total = sum(count for (_,k),count in dist.items() if k>=kmin)
            if n==261:
                assert kmin==n and total==6991**130*6992
            rows.append([e,n,kmin,total])
    assert len(rows)==16
    with (OUT/'equality.csv').open('w',encoding='utf8',newline='') as file:
        sheet = writer(file,lineterminator='\n')
        sheet.writerow(['level','scalars','minimum_runs','text_byte_pairs'])
        sheet.writerows(sorted(rows))
    print('Area-maximizing lengths and run thresholds',sorted(tuple(r[:3]) for r in rows))


def images():
    for stem,t,e in SAMPLES:
        r,automatic,declared = plans(t)
        v,a,old = encode(t,e,declared=True,raw=r)
        u,b,new = encode(t,e,raw=r)
        assert v>u
        if stem[:1] in 'LMQH':
            n = len(t)
            assert tuple(p.bits for p in declared)==(41*n-n//2,43*n,45*n)
            assert tuple(p.bits for p in automatic)==(13*n+16,13*n+18,13*n+20)
            if n==BEST[e][0]:
                assert (v,u)==((39,19) if e=='H' else (28,13))
            else:
                assert (v,u)==(40,20)
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for label,image,p in [('old',old,a),('new',new,b)]:
            (OUT/f'{stem}-{label}.png').write_bytes(image)
            (OUT/f'{stem}-{label}.segments').write_text(
                ''.join(f'{x} {m} {w.hex()}\n' for x,m,w in p.segments),encoding='ascii')
        print(stem,e,len(r),'bytes',v,'to',u,'bits',a.bits,'to',b.bits)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    alphabet()
    reverse()
    ceiling()
    equality()
    images()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
