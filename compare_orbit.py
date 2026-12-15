"""Text-only Java encoder controls for the independent-cursor family."""
from hashlib import sha256
import json
from subprocess import run

from compare_java import grids
from emit import READ_JS
from orbit import example


def verify():
    # Only the text and correction level are passed to these writers.
    for n,level,expected in [(17,'L',(57,57)),(34,'M',(77,81)),
                             (45,'L',(77,81)),(49,'L',(81,81)),(106,'L',(113,113))]:
        t,r = example(n)
        print('n',n,level,len(r),'required',sha256(r).hexdigest(),flush=True)
        for w0,(name,w,_,g,z) in zip(expected,grids(t,level),strict=True):
            assert w==w0 and z and z.valid and z.ec_level==level
            js = run(['node',str(READ_JS)],input=json.dumps(g).encode(),
                     capture_output=True,timeout=20)
            if js.returncode:
                assert b'FormatException' in js.stderr
            js_ok = not js.returncode and json.loads(js.stdout)==[t,level]
            assert (z.text==t)==js_ok==(name=='Nayuki')
            assert z.bytes!=r
            assert len(z.bytes)==len(r)+(4 if name=='ZXing' else 24)
            print(name,'width',w,'bytes',len(z.bytes),'text C++',z.text==t,
                  'JS',js_ok,'exit',js.returncode,'payload',sha256(z.bytes).hexdigest(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
