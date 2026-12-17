from itertools import product
import unittest

from core_encode import first
from emit import stream
from hanzi import raw_bytes
from mappings import reversible
from native_bound import OUT, SAMPLES, prices, sample
from native_pair import encode, plans
from optimize import solve


class Native(unittest.TestCase):
    def test_short(self):
        for n in range(1,6):
            for letters in product('漢汉·、',repeat=n):
                t = ''.join(letters)
                raw = b''.join(reversible(c) if c=='漢' else raw_bytes(c) for c in t)
                a,d = plans(t,raw)
                for i,v in enumerate([1,10,27]):
                    self.assertEqual(a[i].bits,solve(t,raw,i).bits)
                    self.assertLess(a[i].bits,d[i].bits)
                    for p in (a[i],d[i]):
                        self.assertEqual(len(stream(v,p.segments)),p.bits)
                        self.assertEqual(raw,b''.join(w for _,_,w in p.segments))

    def test_controls(self):
        with self.assertRaises(ValueError):
            plans('漢',b'??')
        with self.assertRaises(ValueError):
            plans('漢',b'')
        with self.assertRaises(ValueError):
            plans('”±漢亥',raw_bytes('”±')+reversible('漢')+raw_bytes('亥'))
        t = '€漢'
        r = raw_bytes('€')+reversible('漢')
        self.assertIsNone(plans(t,r)[1])
        with self.assertRaises(ValueError):
            encode(t,r,'Q',declared=True)

    def test_samples(self):
        for e,n,k,h,v,u in SAMPLES:
            key = f'{e}-{n}'
            t,r = sample(n,k,h)
            self.assertEqual(tuple(tuple(p.bits for p in row) for row in plans(t,r)),prices(n,k,h))
            self.assertEqual((OUT/f'{key}.txt').read_text(encoding='utf8').splitlines(),[t,r.hex()])
            x,_,old = encode(t,r,e,declared=True)
            y,_,new = first(t,r,e)
            self.assertEqual((x,y),(v,u))
            self.assertEqual(old,(OUT/f'{key}-old.png').read_bytes())
            self.assertEqual(new,(OUT/f'{key}-new.png').read_bytes())


if __name__=='__main__':
    unittest.main()
