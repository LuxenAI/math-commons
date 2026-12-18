"""All raw strings and minimum byte counts for the fixed 84-scalar text."""
from collections import Counter, defaultdict
from csv import writer
from functools import cache
from itertools import groupby
from math import prod
from pathlib import Path

import core_encode
from core_double import prices
from core_floor import js
from core_scale import plan
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from parallel_reverse import backward, prepare
from projection import SET
from source_eci import single

OUT = Path(__file__).resolve().parent/'out'/'core-three-raw'
SOURCE = Path('core_three_84.txt').read_text(encoding='utf8').splitlines()
TEXT = ''.join(row.split()[0] for row in SOURCE)
PIVOT = TEXT.index('∥')
CAP = capacity(18,'H')
MARK = (20,8,b'\x81a')
BYTE = (20,4,MARK[2])


def catalog():
    # Test every JS native cell. Its output does not depend on the ECI.
    req = [(8,0,bytes((a,b))) for a in (*range(0x81,0xa0),*range(0xe0,0xec))
           for b in range(0x40,0xfd) if b!=127 and (a,b)<=(0xeb,0xbf)]
    req += [(13,0,bytes((a,b))) for a in (*range(0xa1,0xab),*range(0xb0,0xfb))
            for b in range(0xa1,0xff)]
    req += [(4,e,bytes([a])) for e in SET-{2,25,26,30} for a in range(256)]
    req += [(4,e,bytes((a,b))) for e in (20,28,29) for a in range(128,256) for b in range(256)]
    chars = set(TEXT)
    req += [(4,26,c.encode()) for c in sorted(chars)]
    options = defaultdict(set)
    for (m,e,w),c in js(req):
        if c in chars:
            for a in (SET if not e else [e]):
                options[c].add((a,m,w))
    assert set(options)==chars
    assert len(req)==120256 and sum(map(len,options.values()))==2899
    # JS calls 29 GB18030. A four-byte unit needs two ASCII digits,
    # impossible in any clean C++ 29 block for this particular target.
    assert all(not 48<=x<=57 for v in options.values() for e,m,w in v if e==29 for x in w)
    print('JS cells',len(req),'usable labels',sum(map(len,options.values())),'characters',len(chars))
    return options


@cache
def prefixes():
    # Build a C++ trie for just the target alphabet. Enumerate aliases
    # of the raw spelling itself, even if an encoder never emits them.
    words = {}
    pending = set()
    chars = set(TEXT)
    for e in sorted(SET):
        if e==26:
            forms = {c.encode() for c in chars}
        else:
            sizes = (1,2) if e in (20,25,28,29,30) else (1,)
            forms = (x.to_bytes(n,'big') for n in sizes for x in range(1<<(8*n)))
        for w in forms:
            c = single(e,w)
            if c in chars:
                words[e,w] = c
                pending.update((e,w[:i]) for i in range(1,len(w)))
        single.cache_clear()
    assert not set(words)&pending
    assert len(words)==344 and len(pending)==169
    assert all(len(w)==2 and min(w)>=0xa1 for e,w in words if e==29)
    assert all(whole(29,bytes([x]))==chr(x) for x in range(48,58))
    assert {c for (e,w),c in words.items() if e==26}==chars
    print('C++ units',len(words),'unfinished prefixes',len(pending))
    return words,pending


def consume(e,p,w):
    words,pending = prefixes()
    out = ''
    for x in w:
        p += bytes([x])
        if (e,p) in words:
            out += words[e,p]
            p = b''
        elif (e,p) not in pending:
            return None
    return out,p


def support():
    # Only an unfinished C++ scalar fixes the assignment of the next word.
    # Delay segment pricing until after determining all possible paths.
    row = {(0,b'',0,False)}
    options = catalog()
    layers = []
    for i,c in enumerate(TEXT):
        arcs = []
        nxt = set()
        for s in row:
            a,p,j,flag = s
            for word in options[c]:
                e,m,w = word
                if p and (e!=a or i in (PIVOT,PIVOT+1)):
                    continue
                if i==PIVOT and (word!=MARK or j!=i+1):
                    continue
                z = consume(e,p,w)
                if z is None or not TEXT.startswith(z[0],j):
                    continue
                k = j+len(z[0])
                lead = k-i-1
                if lead>3 or (i+1<len(TEXT) and not lead and not z[1]):
                    continue
                t = (e if z[1] else 0,z[1],k,flag or lead==3)
                arcs.append((s,t,word))
                nxt.add(t)
        row = nxt
        layers.append(arcs)
    row = {(0,b'',len(TEXT),True)}
    states = [next(iter(row))]
    slots = []
    for arcs in reversed(layers):
        live = [(s,t,w) for s,t,w in arcs if t in row]
        row = {s for s,t,w in live}
        assert len(row)==1
        states.append(next(iter(row)))
        slots.append({w for s,t,w in live})
    return states[::-1],slots[::-1]


def check_runs(states,slots):
    # Every run that can arise from merging equal adjacent modes and
    # declarations is tested directly, including all choices of spelling.
    [(_,sign)] = js([(4,20,BYTE[2])])
    assert sign=='∥'
    assert whole(20,BYTE[2])=='‖'
    assert all(e!=20 for i in (PIVOT-1,PIVOT+1) for e,m,w in slots[i])
    samples = {}
    blocks = 0
    for i,choices in enumerate(slots):
        for e,m,w in choices:
            todo = [(i+1,w)]
            while todo:
                j,raw = todo.pop()
                key = m,e,raw
                assert samples.setdefault(key,TEXT[i:j])==TEXT[i:j]
                if j<len(TEXT):
                    todo.extend((j+1,raw+v) for a,h,v in slots[j] if (a,h)==(e,m))
            if states[i][1]:
                continue
            todo = [(i+1,w)]
            while todo:
                j,raw = todo.pop()
                if not states[j][1]:
                    assert whole(e,raw)==TEXT[states[i][2]:states[j][2]]
                    blocks += 1
                if j<len(TEXT):
                    todo.extend((j+1,raw+v) for a,h,v in slots[j] if a==e)
    assert all(c==samples[key] for key,c in js(sorted(samples)))
    print('Checked JS segments',len(samples),'C++ blocks',blocks)


def cost(band,a,x):
    e,m,w = x
    return (13 if m in (8,13) else len(w)*8)+12*(a[0]!=e)+HEADER[m][band]*(a[:2]!=x[:2])


def convolve(slots,band):
    base = [min(v) for v in slots]
    total = sum(cost(band,a,b) for a,b in zip([(0,0,b'')]+base,base))
    count = Counter({(sum(len(w) for e,m,w in base),total):1})
    samples = {next(iter(count)):base}
    sizes = {}
    for i,v in enumerate(slots):
        if len(v)<=1:
            continue
        assert 0<i<len(TEXT)-1 and len(slots[i-1])==len(slots[i+1])==1
        a,b,z = base[i-1:i+2]
        def local(x):
            return cost(band,a,x)+cost(band,x,z)
        table = {w:min((local(x)-local(b),x) for x in v if x[2]==w) for _,_,w in sorted(v)}
        # A one-byte spelling can be a prefix of another spelling. Append
        # the forced next word before testing unique decodability.
        row = core_encode.layout(TEXT)
        selected = core_encode.choices(row[i-1][0],row[i],row[i+1][0],band)
        assert {w:local((e,m,w))-local(b) for c,e,m,w in selected}=={
            w:delta for w,(delta,x) in table.items()}
        words = [w+z[2] for w in table]
        assert all(not x.startswith(y) for x in words for y in words if x!=y)
        sizes[i] = len(words)
        nxt = Counter()
        paths = {}
        for key,n in count.items():
            for raw,(delta,x) in table.items():
                new = key[0]+len(raw)-len(b[2]),key[1]+delta
                nxt[new] += n
                if new not in paths:
                    paths[new] = samples[key][:i]+[x]+samples[key][i+1:]
        count,samples = nxt,paths
    assert sizes=={**dict.fromkeys((19,21,23,27,30,33),7),
                   **dict.fromkeys((58,62,64,66,68,70,72),3)}
    assert count.total()==prod(sizes.values())==257298363
    return count,samples


def summary(slots):
    minima = []
    for b in range(3):
        counts,samples = convolve(slots,b)
        best = {n:min(q for k,q in counts if k==n) for n in range(162,182)}
        assert set(best)=={n for n,q in counts}
        minima.append(best)
        if b==1:
            middle = counts,samples
    counts,samples = middle
    fits = Counter()
    with (OUT/'histogram.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['bytes','kanji_bits','byte_bits','raw_strings'])
        for (n,q),c in sorted(counts.items()):
            sheet.writerow([n,q,q+9,c])
    with (OUT/'summary.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['bytes','narrow','middle','wide','raw_strings','kanji_fit','byte_fit','exact_fill'])
        for n in minima[0]:
            hist = {q:c for (k,q),c in counts.items() if k==n}
            values = sum(hist.values()),sum(c for q,c in hist.items() if q<=CAP),sum(
                c for q,c in hist.items() if q+9<=CAP),hist.get(CAP,0)
            fits.update(dict(enumerate(values)))
            sheet.writerow([n,*(m[n] for m in minima),*values])
            print('Raw bytes',n,'middle',minima[1][n],'counts',*values)
    assert list(fits.values())==[257298363,33650,17228,2217]
    assert {q:c for (k,q),c in counts.items() if k==165 and q<=CAP}=={2498:9,2501:36,2502:9,2504:54}
    assert [min(n for n,v in minima[1].items() if v+d<=CAP) for d in (0,9)]==[165,166]
    print('Totals, Kanji fits, Byte fits, exact Kanji fills',*fits.values())
    return samples


def fixed_inputs(samples):
    cases = {}
    paths = {}
    for name,point in [('least',(165,2498)),('fill',(165,2504)),('byte-fit',(166,2471))]:
        path = [(c,*x) for c,x in zip(TEXT,samples[point],strict=True)]
        assert path[PIVOT]==('∥',*MARK)
        t,r,s = plan(path)
        assert t==TEXT and len(r)==point[0] and len(stream(18,s))==point[1]
        cases[name] = t,r,backward(t,r)
        paths[name] = path
        (OUT/f'{name}.txt').write_text(''.join(f'{c} {e} {m} {w.hex()}\n' for c,e,m,w in path),
                                      encoding='utf8')
    valid = prepare(cases)
    for name,(t,r,b) in cases.items():
        bounds = prices(t,r,b,valid)
        for band,d in enumerate(bounds[1]):
            assert core_encode.solve(t,r,band).bits==d
        for mask,word in enumerate((BYTE,MARK)):
            path = paths[name].copy()
            path[PIVOT] = ('∥',*word)
            text,raw,segs = plan(path)
            assert (text,raw)==(t,r)
            bits = tuple(len(stream(v,segs)) for v in (9,10,27))
            assert bits==bounds[mask],(name,bits,bounds[mask])
            ver = 18 if bits[1]<=CAP else 19
            assert all(bits[int(v>=10)+int(v>=27)]>capacity(v,'H') for v in range(1,ver))
            label = ('byte','kanji')[mask]
            (OUT/f'{name}-{label}.png').write_bytes(render(t,r,'H',ver,segs))
            print(name,label,len(r),'bytes',bits,'verified at',ver,'H')


def verify():
    assert len(TEXT)==84 and not set(TEXT)&set(AN) and TEXT.count('∥')==1 and CAP==2504
    OUT.mkdir(exist_ok=True,parents=True)
    states,slots = support()
    print('Unique lead sequence',''.join(str(s[2]-i) for i,s in enumerate(states)))
    rows = core_encode.layout(TEXT)
    assert rows is not None and len(rows)==len(slots)
    for c,source,actual in zip(TEXT,slots,rows,strict=True):
        assert tuple((c,*word) for word in sorted(source))==actual
    check_runs(states,slots)
    fixed_inputs(summary(slots))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
