"""Adjacent controls for the pointwise bound proved in PERIOD_56.md."""
from cuts import proofs
from mappings import CODECS
from optimize import certify
from period_56 import OUT, example
from projection import floor


def main():
    assert 8*240 <= 5*(4*240-572)
    OUT.mkdir(exist_ok=True,parents=True)
    for t in (5,6):
        text,raw = example(t)
        text,raw = text[:-1],raw[:-1]
        for expanded,version,bits in ((False,7,1240),(True,4,449)):
            v,plan,png = certify(text,raw,'L',expanded)
            assert (v,plan.bits) == (version,bits)
            assert next(proofs(text,raw,expanded))['bits'] == bits
            if expanded:
                assert floor(text,raw,0) == bits
                assert sum(len(b)-len(b.decode(CODECS[e])) for e,m,b in plan.segments
                           if m == 4) == t
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{t}-449-{tag}.png').write_bytes(png)
        assert 4*449-1240 == 556
        print('t',t,'7-L to 4-L, X 1240 Y 449, both readers',raw.hex(),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
