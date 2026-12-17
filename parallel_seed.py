"""Reproduce fixed inputs starting with U+0637 or U+0638 and prove their prices."""
import json
from pathlib import Path

from emit import stream
from optimize import capacity
from parallel_counts import graph, minimum
from parallel_full import eci_blocks, live_scalar_graph
from parallel_nine import check, example
from parallel_reverse import verify as backward

OUT = Path('out/parallel-seed')
TARGETS = {
    'pair': (686,833,22902,12809,12802),
    'short': (685,833,22895,12802,12795),
    'narrow': (669,814,22497,12698,12691),
    'long': (687,829,22521,12691,12684),
    'trim': (680,819,22515,12687,12680),
    'merged': (687,831,22536,12628,12621),
    'lift': (678,823,22497,12624,12617),
}


def prefix_bits(label,route,size):
    # Charge an open Byte segment through the last byte in the prefix.
    # On the earlier route the next byte shares that segment.
    parts = []
    for row in (OUT/f'{label}-{route}.txt').read_text().splitlines():
        e,m,data = row.split()
        w = bytes.fromhex(data)
        parts.append((int(e),int(m),w[:size]))
        if size<=len(w):
            assert int(m)==4 and len(w)-size==int(route=='without')
            return len(stream(29,parts))
        size -= len(w)
    raise AssertionError('Prefix exceeds the route')


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k,TARGETS,29,OUT,'parallel_seed.json') for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    assert all(row['versions']==[40,29,29] for row in data.values())
    assert TARGETS['short'][-1]-capacity(28,'L')==547
    t,r = example('pair','parallel_seed.json')
    u,s = example('short','parallel_seed.json')
    assert t[0]==u[0]=='ظ' and t!=u
    assert r==s and t[329:331]=='–ж' and u==t[:329]+'匁'+t[331:]
    print('Same 833 bytes. Different text at scalar offset 329.')
    weights = json.loads(Path(__file__).with_name('parallel_extended.json').read_text())['weights']
    assert TARGETS['narrow'][2]==capacity(39,'L')+1
    assert TARGETS['narrow'][-1]-capacity(28,'L')==443
    assert TARGETS['long'][-1]-capacity(28,'L')==436
    assert TARGETS['trim'][-1]-capacity(28,'L')==432
    assert TARGETS['merged'][-1]-capacity(28,'L')==373
    assert TARGETS['lift'][2]==capacity(39,'L')+1
    assert TARGETS['lift'][-1]-capacity(28,'L')==369
    new_weights = {**weights,chr(0x435):-7}
    for label in TARGETS:
        text,r = example(label,'parallel_seed.json')
        assert text[0]==('ط' if label in ('long','trim','merged','lift') else 'ظ')
        blocks = eci_blocks(text,r,live_scalar_graph(text,r))
        edges = graph(text,r,blocks)
        goal = len(r),len(text)
        price = minimum(edges,goal,weights)
        # The earlier 31 weights leave a seven-bit gap on both new cases.
        assert TARGETS[label][-1]-price==(7 if label in ('merged','lift') else 0)
        stronger = minimum(edges,goal,new_weights)
        assert stronger==TARGETS[label][-1]
        print(label,'local JS',minimum(edges,goal,{}),'original',price,'with U+0435',stronger)
    for tag,prior,total in [('long',12287,12684),('trim',12319,12680),('merged',12175,12621)]:
        source = json.loads(Path(__file__).with_name('parallel_seed.json').read_text())
        n = len(bytes.fromhex(source['cases'][tag]['left']))
        assert n==(369 if tag=='merged' else 371) and prefix_bits(tag,'without',n+94)==prior
        cost = prefix_bits(tag,'kanji',n)
        assert cost==(5864 if tag=='merged' else 5880)
        print(tag,'earlier prefix',prior,'new split',cost,total-cost)
    backward(OUT)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
