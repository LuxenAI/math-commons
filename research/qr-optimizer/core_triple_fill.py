"""One 84-scalar text reaches all 36 boundaries at the four smallest versions."""
from collections import defaultdict
from csv import writer
from pathlib import Path

from core_bits import Edges, MARK
from core_double import prices, upgrade
from core_scale import plan, version_band
from core_triple_curve import Programs, audit, optimum
from emit import render
from optimize import capacity
from parallel_reverse import backward, prepare
from queue_cost import read

OUT = Path(__file__).resolve().parent/'out'/'core-triple-fill'
LEVELS = dict(zip('LMQH',(11,13,16,18),strict=True))


def alternatives(program,path):
    a,p,q = 0,b'',''
    choices = []
    varied = {}
    for i,word in enumerate(path):
        c,e,m,w = word
        assert not p or e==a
        t,r = read(e,p,w)
        assert (q+t)[0]==c
        nxt = e if r else 0,r,(q+t)[1:]
        options = program.words((a,p,q),nxt) if 9<=i<81 else [word]
        a,p,q = nxt
        assert word in options
        by_raw = defaultdict(list)
        for opt in options:
            assert opt[0]==c and opt[2] in (4,8,13)
            by_raw[opt[-1]].append(opt)
        if len(by_raw)>1:
            varied[i] = len(by_raw)
        choices.append(by_raw)
    assert varied=={**dict.fromkeys((19,21,23,27,30,33),7),
                    **dict.fromkeys((58,62,64,66,68,70,72),3)}
    # At the earliest difference, the first byte of the next fixed
    # word resolves the one-byte prefix A1 versus A1 A8 or A1 B1.
    for i in varied:
        following, = choices[i+1]
        codes = [raw+following[:1] for raw in choices[i]]
        assert all(not a.startswith(b) for a in codes for b in codes if a!=b)
    return choices


def catalogue(program,path,choices):
    # A class records every possible outgoing label with its best cost.
    # Count the represented raw strings and retain one representative.
    rows = {(((0,0),),0):(0,(),1)}
    for word,opts in zip(path,choices,strict=True):
        nxt = {}
        for (ys,n),(changes,prefix,count) in rows.items():
            for raw,words in opts.items():
                dest = {}
                program.extend({y:(d,()) for y,d in ys},dest,words)
                key = tuple(sorted((y,d) for y,(d,_) in dest.items())),n+len(raw)
                rank = changes+(raw!=word[-1]),prefix+(raw,)
                total = count
                if key in nxt:
                    b,z,j = nxt[key]
                    rank = min(rank,(b,z))
                    total += j
                nxt[key] = *rank,total
        rows = nxt
    assert sum(k for b,z,k in rows.values())==7**6*3**7
    print('Distinct raw payloads over all lengths',7**6*3**7)
    counts,examples = defaultdict(int),{}
    for (ys,n),(b,z,k) in rows.items():
        if n==168:
            cost = min(d for y,d in ys)
            counts[cost] += k
            if cost not in examples or (b,z)<examples[cost]:
                examples[cost] = b,z
    assert (sum(counts.values()),len(counts))==(46754766,356)
    print('At 168 bytes',sum(counts.values()),'payloads at',len(counts),'route prices')
    with (OUT/'distribution.csv').open('w',encoding='utf8',newline='') as file:
        data = writer(file)
        data.writerow(['middle_bits_on_fixed_route','payloads_168_bytes','min_changed_words'])
        for d in sorted(counts):
            data.writerow([d,counts[d],examples[d][0]])
    return examples,counts


def restore(program,choices,raw):
    row = {0:(0,())}
    for opts,w in zip(choices,raw,strict=True):
        nxt = {}
        program.extend(row,nxt,opts[w])
        row = nxt
    return min(row.values())


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    base = optimum()
    text = plan(base)[0]
    assert len(text)==84 and text.count('∥')==1 and base[8]==MARK
    program = Programs(Edges(),1)
    choices = alternatives(program,base)
    examples,counts = catalogue(program,base,choices)
    cases,words = {},{}
    for level,v in LEVELS.items():
        for slack in range(9):
            d = capacity(v,level)-slack
            b,z = examples[d]
            price,path = restore(program,choices,z)
            t,r,_ = plan(path)
            assert price==d and t==text and len(r)==168 and r.count(MARK[-1])==1
            assert path[8]==MARK and path[7][1]!=20 and path[9][1]!=20
            cases[level,slack] = t,r,backward(t,r)
            words[level,slack] = path
    assert len({r for t,r,_ in cases.values()})==35
    assert cases['L',0][1]==cases['Q',8][1]
    valid = prepare(cases)
    for (level,slack),(t,r,blocks) in cases.items():
        v = LEVELS[level]
        d = capacity(v,level)-slack
        bounds = prices(t,r,blocks,valid)
        assert bounds[1][1]==d and bounds[0][1]==d+9
        path = words[level,slack]
        stem = f'{level}-{slack}'
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for native,label in enumerate(('byte','kanji')):
            route = list(path)
            if not native:
                route[8] = ('∥',20,4,MARK[-1])
            u,s,segs,costs = audit(route)
            assert (u,s)==(t,r) and costs[1]==bounds[native][1]
            # A different header width can change the best segmentation.
            assert all(d>=low for d,low in zip(costs,bounds[native],strict=True))
            assert upgrade(segs)==plan(path)[2]
            version = next(i for i in range(1,41) if capacity(i,level)>=bounds[native][version_band(i)])
            assert version==v+1-native
            (OUT/f'{stem}-{label}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
            (OUT/f'{stem}-{label}.png').write_bytes(render(t,r,level,version,segs))
        print(level,'spare',slack,'route count',counts[d],'fixed minima',bounds,
              'verified versions',v+1,v,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
