"""Optimal fixed-input prices at the 154-byte euro-sign minimum."""
from collections import Counter
from csv import writer
from math import prod
from pathlib import Path

from core_double import prices as reverse_prices
from core_encode import layout, read_product, solve
from core_family import attain, blocks, cover, histogram, parser, plus, step, version
from core_scale import plan
from emit import render, stream
import extra_words
from optimize import capacity
from parallel_reverse import backward, prepare

OUT = Path(__file__).resolve().parent/'out'/'core-euro'
DELTA = (9,11,13)


def validate(layouts):
    graphs = [blocks(s,guess_limit=13) for s in layouts.values()]
    parse,valid = parser(graphs,expected=(123,7))
    count = 0
    for (t,s),(text,graph) in zip(layouts.items(),graphs,strict=True):
        assert t==text and layout(t)==s
        assert s[33]==(('€',28,13,b'\xa2\xe3'),)
        count += cover(s,t,graph,parse,marked={},expected_nodes=76)
        attain(s,t,valid)
    assert len(graphs)==5 and count==860
    print('Five graphs with 76 reachable states each,',count,'choices')


def prices(layouts):
    counts = Counter()
    samples = {}
    for text,s in sorted(layouts.items()):
        assert len(s)==len(text)==84
        for i,r in enumerate(s):
            assert all(c==text[i] for c,e,m,w in r)
            assert len({len(w) for c,e,m,w in r})==1
        assert all({x[-1] for x in s[i]}=={b'\xa4',b'\x80',b'\x88'}
                   and text[i]=='€' for i in range(13,32,2))
        a, = s[39]
        b, = s[41]
        assert a[1:3]==(20,13) and b[1:3]==(20,4)
        assert s[40]==tuple(('帑',20,m,b'\x9b\xe4') for m in (4,8))
        low,high = (plus(step(a,x),step(x,b)) for x in s[40])
        assert tuple(y-x for x,y in zip(low,high,strict=True))==DELTA
        total = 0
        for (n,p),(mult,labels) in histogram(s,sum(len(r)>1 for r in s)).items():
            assert n==154 and p[0]>capacity(9,'L')
            total += mult
            counts[p[1]] += mult
            if p[1] not in samples:
                path = [r[0] for r in s]
                for j,w in labels:
                    path[j] = w
                samples[p[1]] = tuple(path)
        assert total==prod(len({x[-1] for x in r}) for r in s)
    return counts,samples


def census(counts):
    assert counts.total()==12459339 and (min(counts),max(counts))==(3119,3193)
    assert counts[3119]==118098
    changes = Counter()
    for size,k in counts.items():
        for e in 'LMQH':
            old,new = version(e,size+11),version(e,size)
            if old!=new:
                changes[e,old,new] += k
    assert changes=={('Q',19,18):1712421}
    assert counts[capacity(18,'Q')]==295245
    assert sum(k for size,k in counts.items() if size<=capacity(18,'Q'))==9743085
    print('Middle prices',min(counts),max(counts),'distinct',len(counts))
    print('Minimum pairs',counts[3119],'19-Q to 18-Q',changes['Q',19,18],'exact fills',counts[3176])
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['byte_bits','kanji_bits','pairs'])
        for d,k in sorted(counts.items()):
            sheet.writerow([d,d+11,k])


def examples(samples):
    show = {}
    for d in (3119,3176,3193):
        words = samples[d]
        t,r,new = plan(words)
        c,e,m,w = words[40]
        assert m==4 and len(r)==154
        text,raw,old = plan(words[:40]+((c,e,8,w),)+words[41:])
        assert (text,raw)==(t,r)
        assert solve(t,r,1).bits==d
        (OUT/f'{d}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        show[d] = t,r,backward(t,r)
        for label,bits,segments in [('kanji',d+11,old),('byte',d,new)]:
            v = version('Q',bits)
            assert len(stream(v,segments))==bits
            (OUT/f'{d}-{label}.png').write_bytes(render(t,r,'Q',v,segments))
        v,path,_ = extra_words.first(t,r,'Q')
        assert path.bits==d and v==version('Q',d)
        print('Verified both images',d+11,'to',d,'bits at Q')
    valid = prepare(show)
    for t,r,graph in show.values():
        a,b = reverse_prices(t,r,graph,valid,marked=(40,))
        assert a==tuple(solve(t,r,i).bits for i in range(3))
        assert b==plus(a,DELTA)
    print('Reverse scan matched 18 optima')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    layouts = read_product('core_template_euro.txt')
    validate(layouts)
    counts,samples = prices(layouts)
    census(counts)
    examples(samples)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
