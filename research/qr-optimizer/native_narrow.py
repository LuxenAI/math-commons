"""Exact lower rates when the competing QR count fields use narrow widths."""
from fractions import Fraction
from functools import cache

from native_carry import certificate, changes, loop
from native_dot import plans
from native_limit import table

RATES = (Fraction(106,243),Fraction(53,129),Fraction(53,135))


@cache
def step(xb,last,k):
    # Page 31 has not yet encountered a forced Hanzi page. Page 32
    # denotes a one-cell 29 segment whose right end is still open.
    e,prev = last
    h,page = k
    pending = prev==32
    if pending:
        assert not xb
        prev = 29
    if prev!=20 and page==31:
        page = prev
    kanji = page==20
    switched = kanji!=(prev==20)
    split = switched or (prev!=31 and prev!=page)
    x = 13
    if split:
        x += (24 if kanji else 28)+2*xb-pending
    y = 13+12*(e!=h)
    if switched or e!=h:
        # Grant the competing Byte discount even on longer Hanzi runs.
        y += 12 if kanji else 16-int(h==29)
    if not xb and split and page==29:
        page = 32
    return (h,page),x,y


def prove(local,xb):
    a,b,V,L,P = certificate(f'{xb}0',xb,0)
    labels = sorted({s for s,i,o in L})
    idx = {k:j for j,k in enumerate(labels)}
    _,largest,_ = changes(local,V,P,idx)
    low = 1<<62
    count = 0
    for (k,i,o,u,v),d in largest.items():
        for last in labels:
            if (last,i,o) not in L:
                continue
            new,x,y = step(xb,last,k)
            residual = b*y-a*x+L[last,i,o]-L[new,u,v]-d
            assert residual>=0,(last,k,i,o,u,v,residual)
            count += 1
            low = min(low,residual)
    assert len(largest)==329 and low==0
    assert loop(xb,0)==Fraction(a,b)==RATES[xb]
    print('Bands',xb,0,'ratio',RATES[xb],'weights',a,b,'states',len(L),
          'checks',count,'minimum',low)


def verify():
    local = list(table())
    assert len(local)==167895
    for xb in range(3):
        prove(local,xb)
    # Verify actual aligned and shifted prices on two successive turns.
    before = plans(1,False)[2]
    after = plans(2,False)[2]
    delta = [[y.bits-x.bits for x,y in zip(row1,row2,strict=True)]
             for row1,row2 in zip(before,after,strict=True)]
    assert delta==[[486,516,540],[212,216,220]]
    print('One more turn, aligned and shifted changes',delta)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
