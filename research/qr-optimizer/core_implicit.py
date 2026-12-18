"""Character-boundary and no-ECI price proof for all shortest euro-sign cores."""
from collections import Counter
from csv import writer
from functools import cache
from itertools import groupby, product
import json
from pathlib import Path
from subprocess import check_output

from core_encode import choices, first, implicit, implicit_modes, read_product, solve
from core_family import step
from core_floor import js
from core_scale import plan
from emit import render, stream
from guess import agrees
from joint_floor import whole
from optimize import capacity
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-implicit'
START = None,0,0,b''


def cells(w):
    if len(w)!=2:
        return set()
    a,b = w
    result = set()
    if (0x81<=a<=0x9f or 0xe040<=256*a+b<=0xebbf) and 64<=b<=252 and b!=127:
        result.add(8)
    if (0xa1<=a<=0xaa or 0xb0<=a<=0xfa) and 0xa1<=b<=0xfe:
        result.add(13)
    return result


@cache
def data(row):
    return sorted({x[3] for x in row}) if row else [b'']


def boundaries(layouts):
    # Prove by induction that every possible C++ reading with no ECI
    # must consume exactly one table word for each target character.
    triples = set()
    for rows in layouts.values():
        assert rows[len(rows)-68]==(('｡',20,4,b'\xa1'),)
        triples.update(zip(rows,rows[1:]+(None,),rows[2:]+(None,None)))
    assert [a for a in (3,20,26) if single(a,b'\xa1')=='｡']==[20]
    valid = {}
    for r,s,u in triples:
        c = r[0][0]
        assert not c.isascii()
        assert all(len(w)>=2 or w in (b'\xa1',b'\xa2',b'\xb5',b'\xb6') for w in data(r))
        for w,x,y in product(data(r),data(s),data(u)):
            start = w+x+y
            assert len(start)>=4 or u is None
            for n in range(1,min(4,len(start))+1):
                word = start[:n]
                assert word not in (b'\xef\xbb\xbf',b'\xfe\xff',b'\xff\xfe')
                codecs = (3,20,26,32) if 13 in cells(word) else (3,20,26)
                if any(single(a,word)==c for a in codecs):
                    assert word==w
            modes = set()
            if single(20,w)==c:
                modes.add(4)
                if 8 in cells(w):
                    modes.add(8)
            if 13 in cells(w) and single(32,w)==c:
                modes.add(13)
            assert tuple(sorted(modes))==implicit_modes(c,w)
            if modes:
                valid[c,w] = modes
    # Native pairs decode separately. All valid Byte units are reversible.
    for (c,w),modes in valid.items():
        assert modes in ({13},{4},{4,8})
        if 4 in modes:
            assert w.decode('shift_jis')==c
    native = {(m,0,w):c for (c,w),modes in valid.items() for m in modes if m!=4}
    assert dict(js(sorted(native)))==native
    print('Local windows',len(triples),'compatible words',len(valid),'native cells',len(native))


@cache
def options(row):
    c = row[0][0]
    return [(w,implicit_modes(c,w)) for w in data(row) if implicit_modes(c,w)]


@cache
def intervals(run):
    # Every possible Byte segment in a maximal Shift JIS interval.
    return {b''.join(w for w,_ in run[i:j])
            for i in range(len(run)) for j in range(i+1,len(run)+1)}


def segment_check(items):
    possible = sorted(items)
    answers = json.loads(check_output(['node',str(ROOT/'core_guess.js')],
                        input=json.dumps([w.hex() for w in possible]).encode()))
    good = 0
    for w,s in zip(possible,answers,strict=True):
        target = whole(20,w)
        assert target==w.decode('shift_jis')
        assert (target==s)==agrees(w,-20)
        # At the first bad segment the wrong text has already diverged.
        if target!=s:
            assert not target.startswith(s) and not s.startswith(target)
        else:
            good += 1
    print('Possible Byte segments',len(possible),'correct local guesses',good)


def half(rows,items):
    counts = Counter()
    witnesses = {}
    for s in sorted(rows):
        for words in product(*map(options,s)):
            for native,run in groupby(words,key=lambda x:x[1]==(13,)):
                if not native:
                    items.update(intervals(tuple(run)))
            routes = [implicit(words,b) for b in range(3)]
            assert all(routes)
            costs = tuple(p.bits for p in routes)
            guesses = tuple(b''.join(w for e,m,w in p.segments if m==4) for p in routes)
            path = []
            for j,(row,(w,_)) in enumerate(zip(s,words,strict=True)):
                if len(row)==1:
                    path.append(row[0])
                else:
                    # The right half begins at a variable position. Its
                    # preceding fixed Hanzi word is supplied by the caller.
                    before = s[j-1][0] if j else ('典',20,13,b'\xb5\xe4')
                    assert len(s[j+1])==1 and (not j or len(s[j-1])==1)
                    path.append(next(x for x in choices(before,row,s[j+1][0],1) if x[-1]==w))
            old = sum(step(a,b)[1] for a,b in zip([START]+path,path))
            k = costs,old,guesses
            counts[k] += 1
            witnesses.setdefault(k,path)
    return counts,witnesses


def combine(layouts):
    left = {s[:34] for s in layouts.values()}
    right = {s[34:] for s in layouts.values()}
    assert len(left)==11 and len(right)==4046 and len(left)*len(right)==len(layouts)
    assert all(s[-1]==(('典',20,13,b'\xb5\xe4'),) for s in left)
    assert all(s[0]==(('鉉',20,4,b'\xe7\xe9'),('鉉',20,8,b'\xe7\xe9')) for s in right)
    items = set()
    a,p = half(left,items)
    b,q = half(right,items)
    segment_check(items)
    print('Left and right options',a.total(),b.total())
    assert (a.total(),b.total())==(24,23841)
    counts = Counter()
    samples = {}
    for (c,d,u),n in a.items():
        for (e,f,v),m in b.items():
            path = p[c,d,u]+q[e,f,v]
            delta = step(path[33],path[34])[1]-step(START,path[34])[1]
            key = tuple(x+y for x,y in zip(c,e,strict=True)),d+f+delta
            assert all(agrees(x+y,-20) for x,y in zip(u,v,strict=True))
            counts[key] += n*m
            samples.setdefault(key,path)
    assert counts.total()==572184 and len(counts)==4019
    return counts,samples


def versions(costs,declared,level):
    old = next(i for i in range(10,27) if declared<=capacity(i,level))
    new = next(i for i in range(1,27) if costs[int(i>=10)]<=capacity(i,level))
    return old,new


def census(counts):
    assert (min(d for p,d in counts),max(d for p,d in counts))==(2729,3038)
    assert all(max(p)<2553 for p,d in counts)
    assert max(d-p[1] for p,d in counts)==1373
    rows = Counter()
    for (costs,declared),n in counts.items():
        for level in 'LMQH':
            old,new = versions(costs,declared,level)
            assert old>new
            rows[level,old,new] += n
    assert rows=={
        ('L',12,9):355054,('L',12,8):152917,('L',13,9):61546,('L',13,8):2667,
        ('M',14,10):329987,('M',15,10):115939,('M',15,11):71527,('M',14,11):54731,
        ('Q',17,13):297599,('Q',17,12):145616,('Q',18,13):119001,('Q',18,12):9968,
        ('H',20,15):557981,('H',20,14):9073,('H',20,16):5130}
    print('Smaller at all four levels',counts.total(),'pairs')
    print('Transitions',sorted(rows.items()))
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['implicit_narrow','implicit_middle','implicit_wide','declared_middle','pairs'])
        for (costs,d),n in sorted(counts.items()):
            sheet.writerow([*costs,d,n])
    return rows


def images(rows,samples):
    for e,x,y in sorted(rows):
        b = int(y>=10)
        a,d = min((k for k in samples if versions(*k,e)==(x,y)),key=lambda z:(z[0][b],-z[1]))
        t,r,old = plan(samples[a,d])
        assert d==len(stream(x,old))==solve(t,r,1,declared_only=True).bits
        assert tuple(solve(t,r,i).bits for i in range(3))==a
        v,q,image = first(t,r,e)
        assert v==y and a[b]==q.bits and all(not eci for eci,m,w in q.segments)
        stem = f'{e}-{x}-{y}'
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        (OUT/f'{stem}-new.png').write_bytes(image)
        (OUT/f'{stem}-old.png').write_bytes(render(t,r,e,x,old))
        for suffix,segments in [('new',q.segments),('old',old)]:
            (OUT/f'{stem}-{suffix}.segments').write_text(
                ''.join(f'{eci} {m} {w.hex()}\n' for eci,m,w in segments),encoding='ascii')
        print('Verified',stem,len(r),'bytes',d,'to',q.bits,'bits')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    layouts = read_product('core_template83.txt')
    boundaries(layouts)
    counts,samples = combine(layouts)
    images(census(counts),samples)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
