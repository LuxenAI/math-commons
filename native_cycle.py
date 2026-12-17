"""Exact prices for three repeated native patterns with mandatory declarations."""
from csv import writer
from pathlib import Path

from emit import render, stream
from hanzi_bound import fraction, version
from native_exact import shortest
from native_exact_check import costs, sample
from native_pair import cells
from optimize import band_of, capacity
from parallel_full import eci_blocks, live_scalar_graph, lower, segments

OUT = Path(__file__).resolve().parent/'out'/'native-cycle'
# Insertion point in the 67-character frame, characters and raw words.
CYCLES = {
    4:('粳','粳忾粳粳','e2e9e2e9e2e9beac'),
    6:('瑾','瑾瑾圊瑾瑾隱','e8aae0f5e0f5e0f5e8aae8aa'),
    8:('琥','琥琥噫噫噫琥琥鋺','e7fae0e6e0e69a80e0e6e0e6e7fae7fa'),
}
# Columns are narrow, middle and wide count widths.
SLOPES = {4:((154,164,172),(131,140,148)),
          6:((231,246,258),(185,198,210)),
          8:((308,328,344),(238,256,272))}
SAMPLES = [('L',52,37,33),('L',61,40,36),('M',22,28,25),
           ('M',47,40,36),('Q',27,37,34),('H',22,39,36)]


def inputs(period,n):
    t,r,_ = sample('shift')
    key,chars,h = CYCLES[period]
    i = t.index(key)
    w = bytes.fromhex(h)
    return t[:i]+chars*n+t[i:],r[:2*i]+w*n+r[2*i:]


def prices(period,n):
    aligned,shifted = SLOPES[period]
    a = tuple(x+n*y for x,y in zip((1518+(period!=8),1573,1623),aligned,strict=True))
    d = tuple(x+n*y for x,y in zip((2199 if period!=8 else 2187,
                                    2307 if period!=8 else 2295,
                                    2411 if period!=8 else 2399),shifted,strict=True))
    return a,tuple(map(min,zip(a,d)))


def routes(period,n):
    t,r = inputs(period,n)
    data = list(cells(t,r))
    assert len(data)==67+period*n
    aligned = tuple(shortest(t,data,b,aligned=True) for b in range(3))
    optimum = tuple(shortest(t,data,b) for b in range(3))
    assert (costs(aligned),costs(optimum))==prices(period,n),(period,n,costs(aligned),costs(optimum))
    return t,r,aligned,optimum


def scan():
    catalogue = []
    for period in CYCLES:
        _,chars,h = CYCLES[period]
        modes = [m for m,_,w in cells(chars,bytes.fromhex(h))]
        assert len(modes)==period and all(a!=b for a,b in zip(modes,modes[1:]+modes[:1]))
        limit = (capacity(40,'L')-13*67)//(25*period)
        results = {e:[] for e in 'LMQH'}
        for n in range(1,limit+1):
            _,_,a,d = routes(period,n)
            x,y = costs(a),costs(d)
            row = [period,n,*x,*y]
            for e in 'LMQH':
                v,u = version(x,e),version(y,e)
                row += [v,u]
                if v<=40:
                    results[e].append((fraction(v,u),n,v,u))
            catalogue.append(row)
        print('Period',period,'checked repetitions 1 through',limit)
        for e,rows in results.items():
            drop = max(v-u for f,n,v,u in rows)
            print(e,'least fraction, repetitions and versions',min(rows),'largest drop',drop)
            if period==8:
                _,n,v,u = next(s for s in SAMPLES if s[0]==e)
                assert min(rows)==(fraction(v,u),n,v,u)
    with (OUT/'prices.csv').open('w',encoding='ascii',newline='') as file:
        sheet = writer(file,lineterminator='\n')
        sheet.writerow(['period','repeats','aligned_1','aligned_10','aligned_27','best_1','best_10','best_27']+
                       [f'{e}_{tag}' for e in 'LMQH' for tag in ('aligned','best')])
        sheet.writerows(catalogue)


def images():
    for e,n,v,u in SAMPLES:
        t,r,aligned,best = routes(8,n)
        stem = f'{e}-{n}'
        assert (v,u)==(version(costs(aligned),e),version(costs(best),e))
        if e=='L':
            # Independently allow all segment boundaries and both text positions.
            blocks = eci_blocks(t,r,live_scalar_graph(t,r))
            scores = lower(t,r,blocks,segments(r,blocks))
            assert tuple(map(min,zip(*(p for p,_ in scores.values()),strict=True)))==costs(best)
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for label,row,ver in [('aligned',aligned,v),('best',best,u)]:
            p = row[band_of(ver)]
            assert len(stream(ver,p.segments))==p.bits and all(a>0 for a,m,w in p.segments)
            image = render(t,r,e,ver,p.segments)
            (OUT/f'{stem}-{label}.png').write_bytes(image)
            (OUT/f'{stem}-{label}.segments').write_text(''.join(
                f'{a} {m} {w.hex()}\n' for a,m,w in p.segments),encoding='ascii')
        print(stem,len(r),'bytes',v,'to',u,'bits',aligned[band_of(v)].bits,'to',best[band_of(u)].bits)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    images()
    scan()
