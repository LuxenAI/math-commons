"""Three Kanji-to-Byte joins on every shortest EE E3 core."""
from collections import Counter
from csv import writer
from math import prod
from pathlib import Path

from core_encode import shortest_layouts, solve
from core_double import prices as reverse_prices
from core_family import attain, blocks, cover, histogram, parser, plus, step, version
from core_scale import plan
from emit import render, stream
import extra_words
from optimize import capacity
from parallel_reverse import backward, prepare

OUT = Path(__file__).resolve().parent/'out'/'core-byte-join'
EDITS = (16,45,57)
DELTA = (9,11,13)


def validate(layouts):
    graphs = [blocks(row,guess_limit=31) for row in layouts.values()]
    parse,valid = parser(graphs,expected=(196,12))
    count = 0
    for (t,rows),(text,graph) in zip(layouts.items(),graphs,strict=True):
        assert t==text and len(t)==79 and '∥' not in t
        assert rows[31]==(('魲',20,4,b'\xee\xe3'),)
        count += cover(rows,t,graph,parse,marked={},expected_nodes=67)
        attain(rows,t,valid)
    assert len(graphs)==1860 and count==481024
    print('1860 graphs, 67 reachable states each,',count,'choices')


def join_prices(rows):
    for i,c in zip(EDITS,'俶喧脂',strict=True):
        a, = rows[i-1]
        b, = rows[i+1]
        byte,kanji = rows[i]
        assert a[1:3]==(20,13) and b[1:3]==(20,4)
        assert byte==(c,20,4,kanji[3]) and kanji==(c,20,8,byte[3])
        assert len(byte[3])==2 and len(b[3])==1
        x,y = (plus(step(a,z),step(z,b)) for z in (byte,kanji))
        assert tuple(h-l for h,l in zip(y,x,strict=True))==DELTA


def prices(layouts):
    counts = Counter()
    samples = {}
    for text,rows in sorted(layouts.items()):
        assert len(text)==len(rows)==79
        join_prices(rows)
        for j,row in enumerate(rows):
            assert all(c==text[j] for c,e,m,w in row)
            data = {x[-1] for x in row}
            assert all(not w.startswith(v) for w in data for v in data if w!=v)
        total = 0
        for (n,p),(mult,labels) in histogram(rows,sum(len(r)>1 for r in rows)).items():
            key = n,p[1]
            counts[key] += mult
            total += mult
            if key not in samples:
                words = [v[0] for v in rows]
                for j,w in labels:
                    words[j] = w
                samples[key] = tuple(words)
        assert total==prod(len({x[-1] for x in r}) for r in rows)
    assert counts.total()==18558309 and min(n for n,d in counts)==153
    assert min(d for n,d in counts)==2487 and max(d for n,d in counts)+33<=capacity(26,'H')
    return counts,samples


def census(counts):
    transitions,exact,overlap = Counter(),Counter(),Counter()
    for (n,bits),c in counts.items():
        levels = ''
        for e in 'LMQH':
            old,new = version(e,bits+33),version(e,bits)
            assert old-new in (0,1)
            if old>new:
                levels += e
                transitions[e,new] += c
                if bits==capacity(new,e):
                    exact[e,new] += c
        overlap[levels] += c
    print('Prices',min(d for n,d in counts),max(d for n,d in counts),'buckets',len(counts))
    print('Raw sizes',min(n for n,d in counts),max(n for n,d in counts))
    print('Transitions',sorted(transitions.items()))
    print('Exact',sorted(exact.items()))
    print('Joint savings',sorted(overlap.items()))
    print('Fixed pairs with at least one smaller grid',counts.total()-overlap[''])
    savings = [sum(c for (n,bits),c in counts.items() for e in 'LMQH'
                   if version(e,bits+33)>version(e,bits+33-11*k)) for k in range(4)]
    print('Counts by number of joins',savings)
    assert len(counts)==951 and max(d for n,d in counts)==2718
    assert savings==[0,3208236,6831360,11105926]
    assert transitions=={('H',18):1025,('H',19):8808,('L',11):3398179,
                         ('M',13):3088870,('Q',16):4609044}
    assert exact=={('H',18):115,('L',11):171888,('M',13):57613,('Q',16):217320}
    assert overlap=={'':10432923,'H':9833,'L':417639,'LQ':2980540,'M':3088870,'Q':1628504}
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['bytes','byte_bits','kanji_bits','pairs'])
        for (n,d),c in sorted(counts.items()):
            sheet.writerow([n,d,d+33,c])
    return sorted(transitions)


def examples(samples,levels):
    targets = {}
    for e,v in levels:
        # Prefer an exact fill, then the shortest raw length at that price.
        bits,n = max((d,-n) for n,d in samples if d<=capacity(v,e)<d+33)
        n = -n
        fixed = samples[n,bits]
        t,r,segs = plan(fixed)
        targets[e,v] = t,r,backward(t,r)
        assert len(r)==n and all(fixed[j][2]==4 for j in EDITS)
        assert solve(t,r,1).bits==bits
        stem = f'{v}-{e}'
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for k in range(4):
            words = list(fixed)
            for j in EDITS[k:]:
                c,eci,m,w = words[j]
                words[j] = (c,eci,8,w)
            text,raw,changed = plan(words)
            assert (text,raw)==(t,r)
            for b,test in enumerate((9,10,27)):
                size = len(stream(test,changed))
                # The unchanged part of this witness was priced at middle
                # widths. Other bands can prefer a different label elsewhere.
                assert size==len(stream(test,segs))+(3-k)*DELTA[b]
                assert size>=solve(t,r,b).bits+(3-k)*DELTA[b]
            version_k = version(e,bits+11*(3-k))
            image = render(t,r,e,version_k,changed)
            (OUT/f'{stem}-{k}.png').write_bytes(image)
        new,path,_ = extra_words.first(t,r,e)
        assert (new,path.bits)==(v,bits)
        print('Verified four images for',stem,n,'bytes',bits+33,'to',bits,'bits')
    valid = prepare(targets)
    for t,r,paths in targets.values():
        prices = reverse_prices(t,r,paths,valid,marked=EDITS)
        base = tuple(solve(t,r,b).bits for b in range(3))
        for mask in range(8):
            assert prices[mask]==tuple(d+mask.bit_count()*k for d,k in zip(base,DELTA,strict=True))
    print('Full reverse prices matched',len(targets)*8*3,'constrained optima')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    layouts = shortest_layouts(2)
    validate(layouts)
    counts,samples = prices(layouts)
    examples(samples,census(counts))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
