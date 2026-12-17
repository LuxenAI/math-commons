"""A failed implicit Latin-1 guess can change a certificate at any capacity."""
from guess import agrees
from guess_floor import price
from mappings import units, PLAIN
from optimize import band_of, capacity
from text_classes import classes, minimum
from utf8_floor import byte_limit


def verify(readers=False,old_module=None):
    from emit import render,stream
    # Neither character has packed or native modes, and Latin-1 is
    # the only implicit one-byte choice for the exclamation marks.
    assert not any(c in PLAIN or 20 in units(c) and len(units(c)[20])==2 for c in 'a¡')
    assert units('¡')[3]==b'\xa1' and 20 not in units('¡')
    total = images = 0
    for e in 'LMQH':
        for v in range(1,41):
            b = band_of(v)
            cap = capacity(v,e)
            n = byte_limit(v,e)
            text = 'a'*(n-3)+'¡¡¡'
            raw = text.encode('latin1')
            assert not agrees(raw,-3)
            before = 8*n+(12,20,20)[b]
            assert before==cap-4
            for declared in (False,True):
                assert minimum(classes(text),b,declared)[0]<=before
                if old_module:
                    assert old_module.floors(text,declared)[b]['lower_bits']==before
                assert price(text,b,declared)==cap+8
                total += 1
            # Earlier versions cannot fit even one-byte spellings.
            if v>1:
                assert byte_limit(v-1,e)<n
            if v<40:
                plan = [(3,4,raw)]
                size = len(stream(v+1,plan))
                assert size==before+12+8*(v==9) and size<=capacity(v+1,e)
                if readers:
                    render(text,raw,e,v+1,plan)
                    images += 1
        print(e,'39 next-version witnesses, version 40 infeasible',flush=True)
    print('Price comparisons',total,'reader pairs',images,flush=True)


if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify('--readers' in sys.argv)
