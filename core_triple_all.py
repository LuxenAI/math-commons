"""Full fixed-input optimality and version savings for the 84-scalar family."""
from collections import Counter
from csv import writer
from math import prod
from pathlib import Path

import core_encode
from core_double import upgrade
from core_family import PAIR, attain, blocks, cover, histogram, parser, version
from core_scale import plan
from core_triple_curve import audit
from emit import render
from core_three_raw import TEXT, convolve, support
from optimize import capacity

OUT = Path(__file__).resolve().parent/'out'/'core-triple-all'


def validate():
    _,slots = support()
    rows = tuple(tuple((c,*x) for x in sorted(v)) for c,v in zip(TEXT,slots,strict=True))
    assert rows==core_encode.layout(TEXT)
    assert TEXT.count('∥')==1 and rows[8]==(('∥',20,8,PAIR),)
    # Include the less efficient Byte reading before checking competing streams.
    both = rows[:8]+(rows[8]+(('∥',20,4,PAIR),),)+rows[9:]
    assert both[:9]==tuple(core_encode.table()[str(i)] for i in range(9))
    assert all(x[1] not in (2,3,27) for row in both for x in row)
    t,graph = blocks(both)
    assert t==TEXT
    parse,valid = parser([(t,graph)],expected=(182,12))
    count = cover(both,t,graph,parse,marked={8:1},expected_nodes=79)
    attain(both,t,valid)
    assert count==526
    print('Reachable declaration states',79,'block and segment choices',count)
    return both,slots


def prices(rows,slots):
    # Use one option for each distinct raw alternative. The following
    # fixed word distinguishes alternatives even where a byte is a prefix.
    for i,row in enumerate(rows):
        if len(row)>1:
            after, = rows[i+1]
            codes = {word[-1]+after[-1] for word in row}
            assert all(not a.startswith(b) for a in codes for b in codes if a!=b)
    count = prod(len({x[-1] for x in row}) for row in rows)
    table = Counter({key:v[0] for key,v in histogram(rows,14).items()})
    assert count==table.total()==257298363
    assert len(table)==15418
    print('Distinct inputs',count,'length and price buckets',len(table))
    for band in range(3):
        projected = Counter()
        for (n,p),c in table.items():
            projected[n,p[band]] += c
        assert projected==convolve(slots,band)[0]
        print('Band',band,'price range',min(v for n,v in projected),max(v for n,v in projected))
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f)
        sheet.writerow(['bytes','narrow','middle','wide','inputs'])
        for (n,p),c in sorted(table.items()):
            sheet.writerow([n,*p,c])
    return table


def census(table):
    assert min(p[0] for n,p in table)>capacity(9,'L')
    savings = Counter()
    transitions = Counter()
    exact = Counter()
    for (n,p),c in table.items():
        levels = ''
        for level in 'LMQH':
            before,after = (version(level,p[1]+d) for d in (9,0))
            assert before-after in (0,1)
            transitions[level,before,after] += c
            if before!=after:
                levels += level
                exact[level,after] += c*(capacity(after,level)==p[1])
        savings[levels] += c
    assert savings.total()==table.total()
    assert savings=={'':224799949,'H':19332863,'L':1021583,'LQ':146589,'M':10596371,'Q':1401008}
    assert exact=={('H',18):2217,('H',19):2263332,('L',11):146589,
                   ('M',13):1261451,('Q',16):191242}
    print('Version saving at exactly these levels',sorted(savings.items()))
    with (OUT/'versions.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f)
        sheet.writerow(['level','byte_version','kanji_version','inputs','exact_fills_when_smaller'])
        for (level,old,new),count in sorted(transitions.items()):
            sheet.writerow([level,old,new,count,exact[level,new] if old!=new else 0])
        for level in 'LMQH':
            print(level,'saves',sum(n for s,n in savings.items() if level in s),
                  'transitions',sorted((v,w,n) for (s,v,w),n in transitions.items() if s==level))
    print('Exact fills',sorted(exact.items()))
    print('Saved at one or more levels',table.total()-savings[''])
    print('All level and input combinations saved',sum(len(s)*n for s,n in savings.items()))


def fills(slots):
    counts,samples = convolve(slots,1)
    for level,v,size,want in [('L',11,164,2106),('M',13,162,972),('Q',16,164,4050),
                              ('H',18,165,54),('H',19,163,7290)]:
        cap = capacity(v,level)
        assert size==min(n for n,d in counts if d==cap)
        assert counts[size,cap]==want
        path = [(c,*w) for c,w in zip(TEXT,samples[size,cap],strict=True)]
        assert path[8]==('∥',20,8,PAIR)
        t,r,k = plan(path)
        assert len(r)==size and t==TEXT
        stream = core_encode.solve(t,r,1)
        assert stream.bits==cap
        stem = f'{v}-{level}'
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for label,mode,d in [('byte',4,9),('kanji',8,0)]:
            path[8] = ('∥',20,mode,PAIR)
            text,raw,segs,costs = audit(path)
            assert (text,raw)==(t,r) and upgrade(segs)==k
            assert costs[1]==cap+d
            qr = version(level,costs[1])
            assert qr==v+(mode==4)
            (OUT/f'{stem}-{label}.png').write_bytes(render(t,r,level,qr,segs))
        print(stem,'exact fill at',size,'bytes, inputs',want,'both images verified')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    rows,slots = validate()
    census(prices(rows,slots))
    fills(slots)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
