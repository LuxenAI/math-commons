"""All 7-Q to 4-Q count minima and the inverse budget table."""
import period_q as low
import period_q12 as middle
import period_q14 as next_two
import period_q15 as high
from cuts import factors
from kanji_cut import segments
from optimize import first
from period import price
from period_43 import count
from projection import floor

PRICES = (*low.Y, middle.Y[11], middle.Y[12], 353, 369, 374, 377)


def example(t):
    if not 0<=t<len(PRICES):
        raise ValueError(t)
    source = low if t<=10 else middle if t<=12 else next_two if t<=14 else high
    return source.example(t)


def check():
    best = {}
    for t,y in enumerate(PRICES):
        text,raw = example(t)
        v,x = first(text,raw,'Q',False)
        w,p = first(text,raw,'Q')
        assert (v,w,p.bits,count(p.segments))==(7,4,y,t)
        assert 608<x.bits<=704 and 272<y<=384
        assert floor(text,raw,0)==y
        for expanded,plan in ((False,x),(True,p)):
            chains = list(factors(text,raw,expanded))
            assert chains and all(not implicit for implicit,_ in chains)
            assert min(segments(row) for _,row in chains)==plan.bits
        d = y-price(t,0) if t else None
        if t:
            best[d] = min(best.get(d,(385,0)),(y,t))
        print('t',t,'strict',x.bits,'expanded',y,'excess',d,'bytes',len(raw))
    frontier = []
    for d,(y,t) in sorted(best.items()):
        if not frontier or y<frontier[-1][1]:
            frontier.append((d,y,t))
    assert frontier==[(35,377,16),(40,374,15),(43,353,13),(48,350,12),
                      (51,329,10),(56,326,9),(59,305,7),(72,302,5),(80,278,2)]
    print('Least qualifying Y by budget',frontier)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    middle.catalogue()
    check()
