"""Count savings against choosing a native QR mode wherever available."""
from collections import Counter
from csv import DictReader, writer
from functools import cache
from math import prod
from pathlib import Path

from core_byte_join import DELTA, OUT as FISH
from core_double import prices as reverse
from core_encode import read_product, shortest_layouts, solve
from core_euro import OUT as EURO
from core_family import plus, step, version
from core_scale import plan
from emit import render, stream
from optimize import capacity
from parallel_reverse import backward, prepare

OUT = Path(__file__).resolve().parent/'out'/'core-native'


@cache
def prices(before,row,after):
    result = []
    for w in sorted({x[-1] for x in row}):
        choices = [(plus(step(before,x),step(x,after)),x) for x in row if x[-1]==w]
        native = [y for y in choices if y[1][2] in (8,13)] or choices
        old = min(native,key=lambda v:v[0][1])[1]
        new = min(choices,key=lambda v:v[0][1])[1]
        # Neighboring labels stay fixed. Each table entry contributes
        # the two transition charges that depend on this choice.
        best = tuple(map(min,zip(*(p for p,x in choices))))
        base = tuple(map(min,zip(*(p for p,x in native))))
        delta = tuple(y-x for x,y in zip(best,base,strict=True))
        if delta[1]:
            assert delta==DELTA
            assert new[1:3]==(20,4) and old[1:3]==(20,8)
            assert {x[2] for _,x in choices}=={4,8}
        result.append((best[1],delta[1],new,old))
    return tuple(result)


def histogram(layouts):
    counts = Counter()
    examples = {}
    changed = set()
    for t,rows in sorted(layouts.items()):
        fixed = 0
        partial = {(0,0):(1,())}
        for i,r in enumerate(rows):
            before = rows[i-1] if i else ((None,0,0,b''),)
            if len(r)>1:
                assert len(before)==len(rows[i+1])==1
                nxt = {}
                for low,extra,new,old in prices(before[0],r,rows[i+1][0]):
                    if extra:
                        changed.add((i,new[0]))
                    for (x,y),(n,path) in partial.items():
                        key = x+low,y+extra
                        m,record = nxt.get(key,(0,path+((i,new,old),)))
                        nxt[key] = m+n,record
                partial = nxt
            elif len(before)==1:
                fixed += step(before[0],r[0])[1]
        assert sum(n for n,_ in partial.values())==prod(len({x[-1] for x in r}) for r in rows)
        for (x,y),(n,path) in partial.items():
            key = x+fixed,y
            counts[key] += n
            examples.setdefault(key,(rows,path))
    print('Sites with lower Byte cost',sorted(changed))
    return counts,examples


def census(counts,name):
    original = Counter()
    with ((FISH if name=='fish' else EURO)/'prices.csv').open(encoding='utf8') as f:
        for v in DictReader(f):
            original[int(v['byte_bits'])] += int(v['pairs'])
    final,changes,savings,by_price = Counter(),Counter(),Counter(),Counter()
    baseline = 33 if name=='fish' else 11
    added = 0
    for (d,w),n in sorted(counts.items()):
        savings[w] += n
        by_price[d] += n
        levels,old_levels = '',''
        for e in 'LMQH':
            v = version(e,d)
            if v<version(e,d+w):
                assert version(e,d+w)==v+1
                levels += e
                changes[e,v] += n
            if v<version(e,d+baseline):
                old_levels += e
        final[levels] += n
        if levels and not old_levels:
            added += n
    assert by_price==original
    if name=='fish':
        assert savings=={33:14805560,44:3609298,55:143451}
        assert final=={'':10065297,'H':9833,'L':296690,'LQ':3349935,'M':3208050,'Q':1628504}
        assert added==367626
    else:
        assert savings=={11:8621154,22:3838185}
        assert final=={'':10215477,'Q':2243862}
        assert added==531441
    print('Pairs',counts.total(),'by savings',sorted(savings.items()))
    print('Transitions',sorted(changes.items()))
    print('Smaller grid',counts.total()-final[''],'additional pairs',added)
    with (OUT/f'{name}.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['optimal_bits','native_bits','pairs'])
        for (d,w),n in sorted(counts.items()):
            sheet.writerow([d,d+w,n])


def image_pair(examples,e,v,w,baseline):
    cap = capacity(v,e)
    d = max(d for d,y in examples if y==w and d+baseline<=cap<d+w)
    rows,path = examples[d,w]
    selected = [i for i,new,old in path if new[2]!=old[2]]
    assert len(selected)*11==w
    stem = f'{v}-{e}-{w}'
    data = []
    for pos,label,bits in [(1,'best',d),(2,'native',d+w)]:
        words = [r[0] for r in rows]
        for item in path:
            words[item[0]] = item[pos]
        t,r,segments = plan(words)
        u = version(e,bits)
        assert len(stream(u,segments))==bits
        (OUT/f'{stem}-{label}.png').write_bytes(render(t,r,e,u,segments))
        data.append((t,r))
    assert data[0]==data[1] and solve(t,r,1).bits==d
    (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
    print('Verified',stem,len(r),'bytes',d+w,'to',d,'sites',selected)
    return t,r,backward(t,r),selected


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    inputs = []
    for name,layouts in [('fish',shortest_layouts(2)),('euro',read_product('core_template_euro.txt'))]:
        counts,examples = histogram(layouts)
        census(counts,name)
        if name=='fish':
            for e,v,w in [('L',11,55),('M',13,44),('Q',16,55)]:
                inputs.append(image_pair(examples,e,v,w,33))
        else:
            inputs.append(image_pair(examples,'Q',18,22,11))
    valid = prepare({i:data[:3] for i,data in enumerate(inputs)})
    tests = 0
    for t,r,graph,sites in inputs:
        result = reverse(t,r,graph,valid,marked=sites)
        low = tuple(solve(t,r,i).bits for i in range(3))
        for mask,prices in enumerate(result):
            assert prices==tuple(x+mask.bit_count()*d for x,d in zip(low,DELTA,strict=True))
            tests += 3
    print('Independent reverse prices',tests)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
