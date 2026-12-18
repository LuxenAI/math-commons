"""A sharp area bound for strict native Kanji and Hanzi with exact bytes."""
from collections import Counter
from csv import writer
from fractions import Fraction
from pathlib import Path

from core_native_align import native
from hanzi_bound import fraction, version
from mappings import HANZI, PLAIN, reversible, SHARED
from native_pair import encode, plans
from optimize import band_of, capacity
from projection import SET
from source_eci import single

OUT = Path(__file__).resolve().parent/'out'/'native-pair'
# Level, cells, total runs, Hanzi runs, declared version, automatic version.
SAMPLES = [('Q',10,10,5,5,3),('L',325,323,161,31,24),('M',237,237,119,30,23),
           ('H',142,141,71,31,24),('Q',302,302,151,40,33)]


def alphabet():
    words,_ = native()
    sjis = {(chr(i),w) for i in range(65536) if (w:=reversible(chr(i))) and len(w)==2}
    assert len(sjis)==6872 and len(HANZI)==7104
    assert words==sjis|set(PLAIN.items())
    readings = Counter()
    left = []
    right = []
    chars = {c for c,w in words}
    for c,w in sorted(words):
        assert min(w)>=64
        if len(c.encode())==3 and c.encode().endswith(w):
            right.append((c,w.hex()))
        for e in sorted(SET|{32}):
            assert single(e,w[1:])!=c
            if single(e,w[:1])==c:
                left.append((c,w.hex(),e,single(e,w[1:])))
        if (c,w) in sjis:
            assert [e for e in sorted(SET|{32}) if single(e,w)==c]==[20]
            readings['Kanji'] += 1
        elif HANZI.get(c)==w:
            pages = {e for e in SET|{32} if single(e,w)==c}
            assert pages==({29,30,32} if SHARED.get(c)==w else {29,32})
            readings['Hanzi'] += 1
    assert left==[('ˇ','a1a6',21,'¦'),('‘','a1ae',9,'®'),('”','a1b1',15,'±')]
    assert right==[('亥','baa5')] and not {'¦','®'}.intersection(chars)
    print('Short left readings',left,'long right readings',right)
    print('Strict native cells',sum(readings.values()),sorted(readings.items()))


def prices(n,k,t):
    # Spend spare cells on singleton Hanzi runs first. Each such run
    # otherwise admits the one-bit Byte discount at narrow widths.
    auto = tuple(13*n+(12+2*b)*k+4*t for b in range(3))
    declared = tuple(x+12*k-(max(0,t-(n-k)) if b==0 else 0) for b,x in enumerate(auto))
    return auto,declared


def ceilings():
    rows = []
    for level in 'LMQH':
        results = []
        for u in range(1,41):
            b = band_of(u)
            s = capacity(u,level)
            limit = (0,)
            for k in range(1,s//(25+2*b)+1):
                for t in sorted({k//2,(k+1)//2}):
                    n = (s-(12+2*b)*k-4*t)//13
                    if n<k:
                        continue
                    a,d = prices(n,k,t)
                    assert a[b]<=s<a[b]+13
                    limit = max(limit,(min(40,version(d,level)),n,k,t))
            v,n,k,t = limit
            results.append((fraction(v,u),u,v))
            rows.append((level,u,s,v,n,k,t))
        _,_,_,_,v,u = next(row for row in SAMPLES if row[0]==level)
        assert min(results)==(fraction(v,u),u,v)
        assert max(y-x for _,x,y in results)==7
        print(level,'minimum fraction and versions',min(results),'largest drop 7')
    with (OUT/'ceilings.csv').open('w',encoding='ascii',newline='') as fp:
        sheet = writer(fp,lineterminator='\n')
        sheet.writerow(['level','auto_limit','capacity','declared_ceiling','cells','runs','hanzi_runs'])
        sheet.writerows(rows)


def sample(n,k,t):
    start = int(2*t>k)
    sizes = [1]*k
    extra = n-k
    for i in range(k):
        if extra and (i+start)%2:
            sizes[i] += 1
            extra -= 1
    sizes[0] += extra
    s = ''.join('漢汉'[(i+start)%2]*b for i,b in enumerate(sizes))
    return s,b''.join({'漢':b'\x8a\xbf','汉':b'\xba\xba'}[c] for c in s)


def images():
    for level,n,k,t,v,u in SAMPLES:
        stem = f'{level}-{n}'
        text,raw = sample(n,k,t)
        a,d = prices(n,k,t)
        assert tuple(tuple(p.bits for p in row) for row in plans(text,raw))==(a,d)
        assert (version(d,level),version(a,level))==(v,u)
        (OUT/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        for explicit,key,w in [(True,'old',v),(False,'new',u)]:
            actual,p,image = encode(text,raw,level,declared=explicit)
            assert actual==w
            (OUT/f'{stem}-{key}.png').write_bytes(image)
            (OUT/f'{stem}-{key}.segments').write_text(
                ''.join(f'{e} {m} {b.hex()}\n' for e,m,b in p.segments),encoding='ascii')
        print(stem,'bytes',len(raw),v,'to',u,'bits',d[band_of(v)],'to',a[band_of(u)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    alphabet()
    ceilings()
    images()
