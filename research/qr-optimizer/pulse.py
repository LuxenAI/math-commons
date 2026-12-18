"""Two characters ahead at forced cuts. See PULSE.md."""
from fractions import Fraction
from pathlib import Path

from cuts import proofs
from five_versions import audit, price, routes, sample
from joint_floor import whole
from optimize import capacity
from orbit import version
from paired import first
from transfer_floor import transfer, window

OUT = Path('out/pulse')
HEAD = ('€”±腽鋺琥剡每藩·×·≠·☆·∵·◆·↑·∥·♂·■·←·∩·℃',
        bytes.fromhex('80a1b1817debf0e7fae0e6d8dfc3bfb7aaa1a4a1c1a1a4a1d9a1a4a1ee'
                      'a1a4a1dfa1a4a1f4a1a4a1fca1a4a1cea1a4a1e1a1a4a1f6a1a4a1fba1a4a1c9a1a4a1e6'))
BODY = ('·⊥·￥·＄·←·∩·℃',
        bytes.fromhex('a1a4a1cda1a4a3a4a1a4a1e7a1a4a1fba1a4a1c9a1a4a1e6'))
TAIL = ('·⊥”¤⊥”↑⊥§∥⊥∫♂￥臧■膏媛←詮娟∩酆樽℃舫愚⊥陟大￥蠑偏蠑ぇ蠑之蠑裂蠑蹊蠑琰蠑梧弌星邯漯崖豈比亥',
        bytes.fromhex('a1a481db8168a1e881dba1b1a1fc81dba1eca1cea1cd81e7a1e1818feab0a1f6b8e0e6c2'
                      'a1fb9146beeaa1c9dbbae9d7a1e6f4b3d3dea1cde8a091e5818fe5bcc6abe5bca4a7'
                      'e5bcd6aee5bcc1d1e5bce6fce5bce7fce5bc8ce6989f90afbaaae4f0d1c2e6af94e4baa5'))
CASE = HEAD,BODY,TAIL


def example(n):
    if n<0:
        raise ValueError
    t,r = sample(CASE,n)
    assert (len(t),len(r)) == (86+12*n,171+24*n)
    return t,r


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    t,r = BODY
    assert whole(30,r[:-2])+whole(28,r[-2:]) == t[2:]+t[:2]
    table = transfer(*CASE)
    print(table,flush=True)
    assert table.start == {(2,0):(928,972,1008),(0,0):(1238,1318,1376)}
    assert table.repeat == {(2,0):{(2,0):(212,216,220)},(0,0):{(0,0):(486,516,540)}}
    assert table.finish == {(2,0):(1885,1965,2045),(0,0):(1871,1963,2041)}
    assert table.max_block == 22
    assert table.zero == (2601,2721,2833)
    assert price(table,0,0)==tuple(p['bits'] for p in proofs(*example(0)))==(2623,2765,2877)
    routes(CASE,table,95)
    for n in range(96):
        assert table.price(n)==(2601+212*n,2721+216*n,2833+220*n)
        assert price(table,n,0)==(2623+486*n,2765+516*n,2877+540*n)
    for n in (37,38):
        check,maximum = window(example(n))
        assert check == {(0,0):table.price(n)} and maximum==22
        print('Whole input',n,check[0,0],flush=True)
    audit('dot',CASE,table,37,'L',40,26,OUT)
    expected = [(38,40,26,94),(26,39,26,71),(15,37,26,47),(11,38,28,33)]
    for level,(n,x,y,last) in zip('LMQH',expected,strict=True):
        trials = []
        for k in range(96):
            a,b = (version(price(table,k,shift),level) for shift in (0,1))
            if a:
                assert b and b<=a
                trials.append((1-Fraction(17+4*b,17+4*a)**2,k,a,b))
            assert (b is not None)==(k<=last)
        saving,*row = max(trials)
        assert row == [n,x,y]
        audit('dot',CASE,table,n,level,x,y,OUT)
        print('Largest relative saving',level,f'{100*float(saving):.5f}%',
              'out of',len(trials),'comparisons',flush=True)
        t,r = example(last)
        v,plan,png = first(t,r,level)
        assert v==40 and plan.bits==table.price(last)[2]
        assert plan.bits<=capacity(40,level)<table.price(last+1)[2]
        (OUT/f'dot-{last}-{level}-paired.png').write_bytes(png)
        print('Version 40',level,'maximum copies',len(trials)-1,'to',last,
              'scalars',len(t),'bytes',len(r),'bits',plan.bits,'spare',
              capacity(v,level)-plan.bits,'both readers',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
