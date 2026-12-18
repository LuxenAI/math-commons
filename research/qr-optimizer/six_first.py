"""Exhaust all attaining inputs at the first divergent and first saving prices."""
from functools import cache
from pathlib import Path

import earliest
from boundary_example import build, RUNS
from earliest_dp import START, END, INF, copy, graph
from paired import js_options

OUT = Path(__file__).resolve().parent/'out'/'six-first'
# Zero-based positions in the 43-scalar template after all ten insertions.
ADDITIONS = ((1,15,4),(5,28,4),(7,20,8),(16,28,4),(18,28,4),
             (20,20,8),(24,28,4),(28,20,8),(30,28,4),(37,28,4))
PAIRED = (1329,1457,1513)
DIV = (1094,1168,1218)


def templates():
    text,raw,_ = build()
    def token(c,e,m):
        byte,native = js_options(c)
        word = byte[e] if m==4 else dict(native)[m]
        return c,word,(e,m)
    labels = [(e,m) for e,m,n in RUNS for _ in range(n)]
    seed = tuple(token(c,*label) for c,label in zip(text,labels,strict=True))
    assert b''.join(w for c,w,label in seed)==raw
    full = list(seed)
    for i,e,m in ADDITIONS:
        full.insert(i,token(full[i][0],e,m))
    assert len(full)==43
    winners = {i:tuple(full[:i]+full[i+1:]) for i,e,m in ADDITIONS if e==28}
    assert len(winners)==6
    return seed,winners


def audit(band,seed,expected):
    ceiling = PAIRED[band]
    y,edges,tail = graph(band,ceiling)
    initial, = seed[:1]
    assert initial==('”',bytes.fromhex('a1b1'),(15,13))
    x,first = copy(((0,0,0),),*initial[:2],band)

    def successors(v,row,k):
        for dy,u,c,w in edges.get(v,()):
            if dy+tail[u]>k:
                continue
            dx,r = copy(row,c,w,band)
            yield (u,r,k-dy),dx-dy,(c,w,u[:2])

    @cache
    def gap(v,row,k):
        if v==END:
            return 0
        return max((step+gap(*u) for u,step,_ in successors(v,row,k)),default=-INF)

    def paths(v,row,k,need):
        # No merging of histories. The cached maximum only prunes
        # subtrees with no qualifying completion.
        if need is not None and gap(v,row,k)<need:
            return
        if v==END:
            assert k==0 and (need is None or need<=0)
            yield ()
            return
        for u,step,token in successors(v,row,k):
            for suffix in paths(*u,None if need is None else need-step):
                yield (token,)+suffix

    assert tail[START]+y==DIV[band]
    minimum = [(initial,)+path for path in paths(START,first,DIV[band]-y,None)]
    assert minimum==[seed]
    # With two lost declarations both sides need at least one
    # assignment-dependent data segment. The cheapest costs 20 bits.
    gaps = [x-y+gap(START,first,ceiling-y-d) for d in (18,40,0)]
    assert gaps[0]<=-12 and gaps[1]<=-24
    found = [(initial,)+path for path in paths(START,first,ceiling-y,1+y-x)]
    assert len(found)==6 and set(found)==set(expected.values())
    print('Width',band,'gap caps at T-18, T-40, T',gaps,
          'first divergence',len(minimum),'first saving',len(found),flush=True)
    gap.cache_clear()


def verify():
    seed,winners = templates()
    for b in range(3):
        audit(b,seed,winners)
    folder = earliest.OUT
    try:
        for i,row in winners.items():
            text = ''.join(c for c,w,label in row)
            raw = b''.join(w for c,w,label in row)
            assert len(text)==42 and len(raw)==80
            narrow = {5:1348,37:1347}.get(i,1349)
            old = narrow,1477,1521
            print('Omit position',i,'expanded gaps',tuple(a-b for a,b in zip(old,PAIRED)))
            earliest.OUT = OUT/str(i)
            earliest.OUT.mkdir(parents=True,exist_ok=True)
            earliest.check(text,raw.hex(),old,PAIRED,(('L',8,8),('Q',12,12)))
    finally:
        earliest.OUT = folder


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
