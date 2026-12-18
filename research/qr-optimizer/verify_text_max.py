"""Upper witness for each nonempty subset of UTF-8 widths."""
from itertools import product
from mappings import PLAIN, units
from optimize import AN, HEADER
from text_qr import plans,payload
from emit import render

def check():
    chars = 'a\u0710\u0915\U0001F600'
    for width,c in enumerate(chars,1):
        assert len(c.encode())==width
        assert c not in PLAIN and c not in AN
        if width>1:
            assert units(c)=={26:c.encode()}
    print('Witness alphabet',*[f'U+{ord(c):04X}' for c in chars],flush=True)
    for declared in (False,True):
        sizes = []
        for band,v in enumerate((9,15,27)):
            n = 0
            for counts in product((0,3),repeat=4):
                if not any(counts):
                    continue
                text = ''.join(c*r for c,r in zip(chars,counts))
                plan = next(plans(text,band,declared=declared))
                bits = HEADER[4][band]+8*len(text.encode())+12*(declared and not text.isascii())
                assert plan.bits==bits
                assert payload(plan)==text.encode()
                render(text,payload(plan),'L',v,plan.segments)
                n += 1
            sizes.append(n)
        print('Declared',declared,'reader pairs by band',sizes,flush=True)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
