"""Exact peak-four prices through length 88 and the shortest fit at 19-H."""
from csv import writer
from pathlib import Path

from core_bits import Edges, MARK
from core_double import prices as reverse_prices, upgrade
from core_four_fits import verify as enumerate_fits
from core_four_price import recover
from core_triple_curve import START, approaches, audit
from core_triple_weight import ByteProgram
from emit import render
from optimize import capacity, HEADER
from parallel_reverse import backward, prepare

OUT = Path(__file__).resolve().parent/'out'/'core-four-curve'
OPTIMA = ((2578,2570,2548,2566,2574),(2760,2756,2727,2740,2753),
          (2870,2862,2832,2846,2858))


def suffixes(program,arcs):
    # Use the final j layers. A shorter bridge can be prefixed with
    # self-loops at the opening singleton to reach 76 steps.
    layers = [{(s+(f,),t+(int(f or len(t[2])==4),)) for s,t in layer for f in (0,1)}
              for layer in arcs]
    result = {}
    for j in range(72,77):
        current = {START:{0:(0,())}}
        for layer in layers[-j:]:
            current = program.advance(current,layer)
        opts = []
        for (a,p,c,hit),row in current.items():
            assert not a and not p and c in '豈姣'
            if hit:
                words = [(c,26,8 if c=='豈' else 13,b'\xe6\xaf'),
                         ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
                opts.extend(program.fixed(row,words).values())
        result[j] = program.select(opts)
    return result


def table(g,arcs):
    assert len(arcs)==76 and sum(map(len,arcs))==2807
    print('41 + 35 split, 36 meetings per side and 2807 layered arcs')
    head = approaches(g)[:11]
    rows = {}
    for band in range(3):
        program = ByteProgram(g,band)
        prefixes = program.prefix(head)
        tails = suffixes(program,arcs)
        marker = 12+HEADER[8][band]+13
        for n in range(84,89):
            values = program.select(
                (d+k+marker,x+(MARK,)+y)
                for i,front in prefixes.items() for j,back in tails.items() if i+j+5==n
                for d,x in front.values() for k,y in back.values())
            cost,path = min(values.values())
            assert len(path)==n and cost==OPTIMA[band][n-84]
            t,r,segs,prices = audit(path,peak=4)
            assert prices[band]==cost
            print('Band',band,'scalars',n,'minimum',cost,'bytes',len(r))
            rows[band,n] = values
        program.words.cache_clear()
    with (OUT/'prices.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f)
        sheet.writerow(['scalars','bytes','narrow','middle','wide'])
        for n in range(84,89):
            assert rows[0,n].keys()==rows[1,n].keys()==rows[2,n].keys()
            for r in sorted(rows[1,n]):
                sheet.writerow([n,r,*(rows[b,n][r][0] for b in range(3))])
    return rows


def images(rows):
    assert capacity(9,'L')<min(OPTIMA[0])
    assert capacity(19,'H')==2728
    fits = sorted((n,r,d) for n in range(84,89) for r,(d,path) in rows[1,n].items()
                  if d<=capacity(19,'H'))
    assert fits==[(86,171,2728),(86,172,2727)]
    assert rows[1,86][170][0]==2729
    cases = {}
    for n,r,d in fits:
        _,p = rows[1,n][r]
        text,raw,segs,costs = audit(p,peak=4)
        assert costs[1]==d and (len(text),len(raw))==(n,r)
        assert p[8]==MARK
        alt = p[:8]+(('∥',20,4,MARK[-1]),)+p[9:]
        t,s,byte,other = audit(alt,peak=4)
        assert t==text and s==raw and upgrade(byte)==segs
        assert tuple(a-b for a,b in zip(other,costs,strict=True))==(3,9,7)
        assert capacity(18,'H')<d<=capacity(19,'H')<other[1]<=capacity(20,'H')
        (OUT/f'{r}.txt').write_text(t+'\n'+raw.hex()+'\n',encoding='utf8')
        for name,v,plan in [('byte',20,byte),('kanji',19,segs)]:
            (OUT/f'{r}-{name}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in plan),encoding='utf8')
            (OUT/f'{r}-{name}.png').write_bytes(render(t,raw,'H',v,plan))
        cases[r] = text,raw,backward(text,raw)
    valid = prepare(cases)
    for size,(t,raw,blocks) in cases.items():
        pair = reverse_prices(t,raw,blocks,valid)
        assert pair[1][1]==rows[1,86][size][0] and pair[0][1]==pair[1][1]+9
        print(size,'bytes, fixed-input lower bounds',pair)
    print('First 19-H at 86 scalars. Both pairs drop from 20-H to 19-H.')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    g = Edges()
    raw = recover(g,76)
    arcs = [{(s[:3],t[:3]) for s,t in layer} for layer in raw]
    images(table(g,arcs))
    enumerate_fits(arcs,g)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
