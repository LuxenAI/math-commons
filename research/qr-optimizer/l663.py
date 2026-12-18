"""Check the one-ASCII omission in row 301 of the L663 search."""
from pathlib import Path

from ascii6 import catalogue
from cuts import proofs
from expanded_prices import arithmetic, cases
from optimize import certify, solve

TEXT = '”北±±”馈±馈ˇ览”ˇĄŔ§·‘ААЄЎЎАРЄЁ±РЊЁБЌЁСЌЈэЈ§ЈВВ\u00a0'
RAW = bytes.fromhex('a1b1b1b1a1c0a1c0a1b1c0a1a1c0c0a1a1a6c0c0a1b1b7a1c0a7a1a4a1ae'
                    'c0c0aaa1a1c0d0aaa8b1d08ca8c18da8d18da3fda3a7a3c2c2a0')


def verify():
    catalogue(Path('.tmp/expanded-L663-rows-301-301-transitions.txt'))
    allowed = [r for r in arithmetic('L',663,endpoints=True,tight=True)
               if r[:3]==(116,23,0) and r[3]<=1 and r[4]<=7 and
               r[5]<=30 and r[8]<=1 and r[10]<=4]
    assert allowed==[(116,23,0,1,d,30,1864,974+90*d,1,0,4) for d in range(8)]
    _,rows = cases('L',663,tight=True)
    affected = [i for i,r in enumerate(rows,1) if
                r[:2]==(104,23) and r[3:6]==(30,0,1) and r[8:]==(1,6)]
    assert len(rows)==3698 and affected==[301]
    assert rows[300]==(104,23,1,30,0,1,7,4,1,6)
    print('Only row 301, eight compatible profiles')
    assert (len(TEXT),len(RAW))==(43,56)
    assert 23-13>1-1+1
    for expanded,prices in ((False,(1456,1757,1771)),(True,(513,533,537))):
        assert tuple(solve(TEXT,RAW,j,expanded).bits for j in range(3))==prices
        assert tuple(c['bits'] for c in proofs(TEXT,RAW,expanded))==prices
        v,plan,png = certify(TEXT,RAW,'L',expanded)
        assert plan.bits==prices[0] and v==(4 if expanded else 8)
        name = 'expanded' if expanded else 'strict'
        folder = Path('out/l663')
        folder.mkdir(exist_ok=True,parents=True)
        (folder/(name+'.png')).write_bytes(png)
        print('Interior only',name,prices,v,'L both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
