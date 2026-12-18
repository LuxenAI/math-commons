"""Check the nine-version theorem and emit both sides of each boundary repair."""
from pathlib import Path

import emit
from guess import admissible
from guess_floor import aligned, price
from mappings import HANZI, PLAIN, SHARED, units
from optimize import HEADER, capacity
import text_proof
from text_qr import first, route, payload

OUT = Path('out/shift-repair')
# Count of halfwidth letters, count of Roman ones, minimum version.
CASES = {'L':(432,626,27),'M':(372,539,29),'Q':(254,368,28),'H':(182,262,27)}


def inequalities():
    # Slack in 59 R - 11 U - 26 D. Charge D a fresh ECI at every
    # non-neutral segment. Payload slopes are per source byte or cell.
    for a,b in ((0,0),(1,1),(1,2),(2,2)):
        for m,r,u,d,count in [(1,4,4,4,0),(2,6,6,6,0),(8,13,13,13,12),
                              (13,13,13,24,12),(4,8,16,8,12),(4,8,24,8,12)]:
            s,t = HEADER[m][a],HEADER[m][b]
            slope = 59*r-11*u-26*d
            assert slope>=0
            debt = 59*s-11*t-26*((HEADER[4][b] if m==13 else t)+count)+slope
            if a==0 and m==4 and u==24:
                assert debt==-48
            elif a==0 and m==13:
                assert debt==144
            else:
                assert debt>=0
        # Already declared or implicit UTF8, up to 2 header bits
        # per segment and one extra declaration for a Latin prefix.
        assert 37*2<=22*14
        assert 37*12<=22*(HEADER[4][a]+8)+4
    assert 37*32==59*20+4
    assert 37*12<=22*21
    for e in 'LMQH':
        for v in range(1,31):
            old,new = capacity(v,e),capacity(v+9,e)
            if v<=9:
                assert 3*old<=new
            else:
                assert 59*old+4<=37*new
    print('Checked payload slopes, header charges and 120 nontrivial version bounds')


def cases():
    OUT.mkdir(exist_ok=True,parents=True)
    for e,(x,y,v) in CASES.items():
        t = 'ﾂ｡'*(x//2)+'漢'*7+'ⅰ'*y
        assert x%2==0 and units('ⅰ')=={26:'ⅰ'.encode()}
        assert 'ⅰ' in PLAIN and 'ⅰ' not in HANZI and 'ⅰ' not in SHARED
        assert units('漢')[20].hex()=='8abf' and '漢' not in PLAIN and set(units('漢'))=={20,26,28}
        assert all(set(units(c))=={20,26} and c not in PLAIN for c in 'ﾂ｡')
        failed = route(t,2,-20)
        assert not admissible(-20,failed.segments)
        assert [m for p,m,w in failed.segments]==[4,8,13]
        base = failed.bits
        assert base==56+8*x+13*(7+y)
        assert payload(failed)==t[:x+7].encode('shift_jis')+PLAIN['ⅰ']*y
        # Minimum over every other aligned route. Cross-check with
        # the independent backward calculation at every band.
        for b in range(3):
            root,explicit = aligned(t,b)
            assert root[-3]>=10**9
            u,d = route(t,b,-26),route(t,b,-2)
            assert u.bits==root[-26] and d.bits==explicit==price(t,b,True)
            assert admissible(3,d.segments)
            control = min((u,d),key=lambda p:p.bits)
            if b<2:
                assert control.bits>capacity((9,26)[b],e)
        assert u.bits==base+16*x and d.bits==base+24+11*y
        assert capacity(v+8,e)<control.bits<=capacity(v+9,e)
        assert len(emit.stream(v+9,control.segments))==control.bits
        before = emit.render(t,payload(control),e,v+9,control.segments)
        qr = first(t,e)
        assert qr.version==v and qr.plan.bits==base+3 and payload(failed)==qr.raw
        assert [len(w) for p,m,w in qr.plan.segments]==[x+2,12,2*y]
        assert admissible(-20,qr.plan.segments)
        receipt = text_proof.record(t,e,False,qr)
        assert receipt['bits_proved_in_band'] and receipt['version_proved']
        (OUT/f'{e}-control.png').write_bytes(before)
        (OUT/f'{e}-control.txt').write_text(t+'\n'+payload(control).hex()+'\n')
        (OUT/f'{e}.png').write_bytes(qr.png)
        text_proof.save(OUT/f'{e}.json',receipt)
        assert text_proof.replay(OUT/f'{e}.json',OUT/f'{e}.png')==receipt
        print(e,len(t),'characters, U',u.bits,'D',d.bits,'failed',base,
              'repaired',qr.plan.bits,'version',v+9,'to',v,'both readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    inequalities()
    cases()
