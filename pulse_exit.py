"""Alternative exit for the two-character lead. See PULSE_EXIT.md."""
from fractions import Fraction
from pathlib import Path

from cuts import proofs
from five_versions import audit, price, routes, sample
from orbit import version
from pulse import HEAD, BODY
from transfer_floor import transfer, window


TAIL = ('·⊥·￥·＄·←·∩”¤∩§↑℃∫∥⊥臧♂￥媛■膏娟■詮樽←酆愚∩舫大℃陟大⊥陟大￥蠑偏蠑ぇ蠑之蠑裂蠑蹊蠑琰蠑梧弌星邯漯崖豈比亥',
        bytes.fromhex('a1a4a1cda1a4a3a4a1a4a1e7a1a4a1fba1a481bfa1b1a1e8a1c9a1eca1fca1e681e7a1ce'
                      'a1cdeab0a1e1818fe6c281a1b8e0beeaa1f69146e9d7a1fbdbbad3dea1c9f4b391e5a1e6'
                      'e8a091e5a1cde8a091e5818fe5bcc6abe5bca4a7e5bcd6aee5bcc1d1e5bce6fce5bce7fc'
                      'e5bc8ce6989f90afbaaae4f0d1c2e6af94e4baa5'))
CASE = HEAD,BODY,TAIL
OUT = Path('out/pulse-exit')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    table = transfer(*CASE)
    print(table,flush=True)
    assert table.start == {(2,0):(928,972,1008),(0,0):(1238,1318,1376)}
    assert table.repeat == {(2,0):{(2,0):(212,216,220)},(0,0):{(0,0):(486,516,540)}}
    assert table.finish == {(2,0):(1996,2074,2152),(0,0):(2285,2402,2500)}
    assert table.max_block==22 and table.zero==(2712,2830,2940)
    assert tuple(p['bits'] for p in proofs(*sample(CASE,0)))==price(table,0,0)==(3037,3204,3336)
    routes(CASE,table,95)
    for n in range(96):
        assert table.price(n)==(2712+212*n,2830+216*n,2940+220*n)
        assert price(table,n,0)==(3037+486*n,3204+516*n,3336+540*n)
    direct = window(sample(CASE,34))
    assert direct==({(0,0):(9920,10174,10420)},22)
    print('Whole input',direct,flush=True)
    for level in 'LMQH':
        examples = []
        for n in range(96):
            a,b = (version(price(table,n,k),level) for k in (0,1))
            if a:
                examples.append((1-Fraction(4*b+17,4*a+17)**2,n,a,b))
            if n==95:
                assert not a and not b
        saving,n,x,y = max(examples)
        audit('exit',CASE,table,n,level,x,y,OUT)
        print(level,'largest grid saving',f'{100*float(saving):.6f}%',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
