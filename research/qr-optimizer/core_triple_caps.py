"""The middle-width price for every feasible raw-byte cap at peak lead three."""
import ctypes as ct
from csv import writer
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from core_bits import Edges, MARK
from core_three import run_search
from core_triple_curve import approaches, audit, bridges
from core_triple_weight import ByteProgram
from emit import render
from optimize import HEADER, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'core-triple-caps'
STEPS = {151:2566,152:2554,162:2549,165:2498,166:2471,167:2444,168:2429,174:2419}


def early(g):
    # At n=89, i=47 could permit an early peak. Increase the lower
    # bound on its weighted price by exactly one 12-bit surcharge.
    with TemporaryDirectory() as tmp:
        so = Path(tmp)/'weight.so'
        run(['g++','-std=c++17','-O3','-fPIC','-shared',
             str(ROOT/'core_triple_weight.cpp'),'-o',str(so)],check=True)
        lib = ct.CDLL(str(so))
        assert run_search(lib,g,1,3,3,1582,738,80,12,True)>=1582
    assert 1582+51+1816==3437+12


def fixed_lengths(g,approach,bridge):
    program = ByteProgram(g,1)
    head,tail = program.prefix(approach),program.suffix(bridge,2)
    assert set(head)==set(range(7,19)) and set(tail)==set(range(66,78))
    marker = 12+HEADER[8][1]+13
    results = {}
    for n in range(78,90):
        by_size = program.select(
            (a+b+marker,x+(MARK,)+y)
            for i,vals in head.items() for j,opts in tail.items() if i+j+5==n
            for a,x in vals.values() for b,y in opts.values())
        results[n] = by_size
    program.words.cache_clear()
    return results


def verify_caps(rows):
    OUT.mkdir(exist_ok=True,parents=True)
    sizes = [min(values) for values in rows.values()]
    assert sizes==[151,152,153,154,155,156,157,158,158,159,159,160]
    print('Raw floors for bridges reaching three, lengths 78 to 89',sizes)
    table = {}
    for limit in range(151,175):
        short = []
        for n,row in rows.items():
            best = min((v for r,v in row.items() if r<=limit),default=None)
            if best:
                short.append(best)
            table[n,limit] = best[0] if best else None
        d,path = min(short)
        # n >= 90, or n = 89 with a peak on the approach.
        other = 3437-12*(limit-90)
        want = STEPS[max(k for k in STEPS if k<=limit)]
        assert min(d,other)==d==want
        text,raw,segs,costs = audit(path)
        assert len(raw)<=limit and costs[1]==d
        print('Cap',limit,'other floor',other,'optimum',d,'witness',len(text),len(raw))
        if limit in STEPS:
            assert len(raw)==limit
            (OUT/f'{limit}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
            (OUT/f'{limit}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
            for level,base in zip('LMQH',(11,13,16,18),strict=True):
                v = next(i for i in range(10,27) if capacity(i,level)>=d)
                assert v==base+int(level=='H' and limit<165)
                (OUT/f'{limit}-{level}.png').write_bytes(render(text,raw,level,v,segs))
    with (OUT/'caps.csv').open('w',encoding='utf8',newline='') as f:
        data = writer(f)
        data.writerow(['byte_cap',*(f'n{n}' for n in rows),'other_floor','minimum_bits'])
        for limit in range(151,175):
            data.writerow([limit,*(table[n,limit] for n in rows),3437-12*(limit-90),
                           STEPS[max(k for k in STEPS if k<=limit)]])
    print('All eight steps verified at L, M, Q and H')


def verify():
    g = Edges()
    early(g)
    verify_caps(fixed_lengths(g,approaches(g,2),bridges(g,2)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
