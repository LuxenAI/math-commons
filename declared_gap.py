"""Sharp certificate gains for texts requiring declarations on non-Latin Byte data."""
from bisect import bisect_left
from pathlib import Path

from check_guess_proof import brute,old_floor
from guess import agrees
from guess_floor import price
from mappings import units,PLAIN,HANZI,SHARED
from optimize import HEADER,capacity
from text_qr import first

LEVELS = 'LMQH'
DROPS = dict(zip(LEVELS,(12,11,12,12),strict=True))
REPEAT = dict(zip(LEVELS,(938,776,532,382),strict=True))


def upper():
    # At each old width reprice every segment at the widest width.
    # An unmarked Latin-1 Byte becomes explicit 3, Kanji becomes
    # explicit 20 and Hanzi becomes explicit UTF-8. Some declarations
    # can be omitted. Packed modes need no change of assignment.
    for band in range(3):
        num,den = [(2,1),(24,13),(24,13)][band]
        for mode in (1,2,4,8,13):
            old = HEADER[mode][band]
            new = HEADER[4 if mode==13 else mode][2]
            if mode in (4,8,13):
                new += 12
            # Check the minimum positive payload and the slope.
            x,y = {1:(4,4),2:(6,6),4:(8,8),8:(13,13),13:(13,24)}[mode]
            assert num*(old+x)>=den*(new+y) and num*x>=den*y
    # A relaxed already-declared path only needs to declare an
    # unmarked Latin-1 Byte prefix. Its actual declarations persist.
    for e,drop in DROPS.items():
        for v in range(1,40-drop):
            num,den = (2,1) if v<=9 else (24,13)
            assert den*capacity(v+drop,e)>=num*capacity(v,e)
        print(e,'upper bound',drop,'versions',flush=True)


def verify(out):
    upper()
    out.mkdir(exist_ok=True,parents=True)
    assert '¡' not in PLAIN and 20 not in units('¡')
    assert units('¡')[3]==b'\xa1' and not agrees(b'\xa1',-3)
    assert units('ⅰ')=={26:'ⅰ'.encode()}
    assert PLAIN['ⅰ']==b'\xa2\xa1' and 'ⅰ' not in HANZI and 'ⅰ' not in SHARED
    for e,k in REPEAT.items():
        text = '¡'+'ⅰ'*k
        relaxed = (36+13*k,46+13*k,48+13*k)
        exact = (40+24*k,48+24*k,48+24*k)
        assert old_floor(text,brute(text,False,False)[1],True)==relaxed
        assert brute(text)[1]==exact
        assert all(price(text,b,True)==exact[b] for b in range(3))
        caps = [capacity(v,e) for v in range(1,41)]
        v = bisect_left(caps,relaxed[2])+1
        w = bisect_left(caps,exact[2])+1
        assert 27<=v<w<=40 and w-v==DROPS[e]
        qr = first(text,e,declared=True)
        assert qr.version==w and qr.plan.bits==exact[2]
        assert qr.plan.segments==((26,4,text.encode()),)
        (out/f'{e}.png').write_bytes(qr.png)
        (out/f'{e}.txt').write_text(text+'\n',encoding='utf8')
        print(e,k,'old',relaxed,'checked',exact,'versions',v,w,flush=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser()
    cli.add_argument('out',type=Path)
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(cli.parse_args().out)
