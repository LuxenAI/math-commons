"""Exercise all five data modes in a verified 26-L symbol with no pad bits."""
from pathlib import Path

from five_versions import audit, sample
from optimize import capacity, solve
from paired import declared
from pulse_exit import BODY, HEAD, TAIL
from transfer_floor import transfer, window

PREFIX = '€12345678901234567890/RIGA QR LAB/📷 exact bytes v2'
START = (PREFIX+HEAD[0][1:],b'\x80'+PREFIX[1:].encode('utf8')+HEAD[1][1:])
CASE = START,BODY,TAIL
OUT = Path('out/exact-fill')


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    n = 36
    table = transfer(*CASE)
    print(table,flush=True)
    assert table.start=={(2,0):(1270,1326,1366),(0,0):(1580,1672,1734)}
    assert table.repeat=={(2,0):{(2,0):(212,216,220)},(0,0):{(0,0):(486,516,540)}}
    assert table.finish=={(2,0):(1996,2074,2152),(0,0):(2285,2402,2500)}
    assert table.max_block==52
    t,r = sample(CASE,n)
    assert (len(t),len(r))==(578,1109)
    x = (20875,22134,23134)
    y = (10686,10960,11218)
    whole = window((t,r))
    assert whole==({(0,0):y},52)
    print('Whole input',whole,flush=True)
    assert table.price(n)==y
    for k in range(3):
        for method,prices in ((solve,x),(declared,y)):
            plan = method(t,r,k)
            assert plan.bits==prices[k] and {m for _,m,_ in plan.segments}=={1,2,4,8,13}
    # The aligned reader row provides the old bound even with ASCII.
    # cuts.proofs is deliberately restricted to text outside Alphanumeric.
    from five_versions import price
    assert price(table,n,0)==x
    assert capacity(26,'L')==y[1]
    audit('full',CASE,table,n,'L',40,26,OUT,packing=False)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
