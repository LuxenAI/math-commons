"""Text-only Java encoder controls for the independent-cursor family."""
from hashlib import sha256
import json
from subprocess import run

from compare_java import grids
from emit import READ_JS
from orbit import example


def verify(pulse=False):
    # Only the text and correction level are passed to these writers.
    if pulse:
        from pulse import example as generate
        cases = [(37,'L',(109,121)),(38,'L',(109,121)),(26,'M',(109,117)),
                 (15,'Q',(105,113)),(11,'H',(105,117)),(94,'L',(161,None))]
    else:
        generate = example
        cases = [(17,'L',(57,57)),(34,'M',(77,81)),
                             (45,'L',(77,81)),(49,'L',(81,81)),(106,'L',(113,113))]
    for n,level,expected in cases:
        t,r = generate(n)
        print('n',n,level,len(r),'required',sha256(r).hexdigest(),flush=True)
        for w0,(name,w,_,g,z) in zip(expected,grids(t,level),strict=True):
            assert w==w0
            if w is None:
                assert pulse and name=='Nayuki' and n==94
                continue
            assert z and z.valid and z.ec_level==level
            js = run(['node',str(READ_JS)],input=json.dumps(g).encode(),
                     capture_output=True,timeout=20)
            if js.returncode:
                assert b'FormatException' in js.stderr
            js_ok = not js.returncode and json.loads(js.stdout)==[t,level]
            assert (z.text==t)==js_ok==(name=='Nayuki')
            assert z.bytes!=r
            extra = (1 if name=='ZXing' else 26+6*n) if pulse else (4 if name=='ZXing' else 24)
            assert len(z.bytes)==len(r)+extra
            print(name,'width',w,'bytes',len(z.bytes),'text C++',z.text==t,
                  'JS',js_ok,'exit',js.returncode,'payload',sha256(z.bytes).hexdigest(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    import sys
    verify(pulse="--pulse" in sys.argv)
