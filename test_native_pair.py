from itertools import product
import unittest

from core_encode import first
from emit import stream
from hanzi import raw_bytes
from mappings import reversible
from native_bound import OUT, SAMPLES, prices, sample
from native_exact import shortest
from native_exact_check import OUT as EXACT, costs, peak, sample as witness
from native_pair import cells, encode, plans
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
        auto,marked = plans('”±漢亥',raw_bytes('”±')+reversible('漢')+raw_bytes('亥'))
        self.assertTrue(marked and all(a.bits<d.bits for a,d in zip(auto,marked)))
        t = '€漢'
        r = raw_bytes('€')+reversible('漢')
        self.assertIsNone(plans(t,r)[1])
        with self.assertRaises(ValueError):
            encode(t,r,'Q',declared=True)

    def test_general_matches_direct(self):
        for letters in product('漢汉·、€',repeat=4):
            t = ''.join(letters)
            raw = b''.join(reversible(c) if c=='漢' else raw_bytes(c) for c in t)
            data = list(cells(t,raw))
            _,marked = plans(t,raw)
            for b in range(3):
                p = shortest(t,data,b)
                self.assertEqual(p.bits if p else None,marked[b].bits if marked else None)

    def test_forced_shift(self):
        t,r,rows = witness('mark')
        self.assertEqual(peak(rows),3)
        auto,d = plans(t,r)
        self.assertEqual(costs(d),(7663,8044,8422))
        self.assertEqual(costs(auto),(4498,4728,4958))
        self.assertIsNone(shortest(t,list(cells(t,r)),1,aligned=True))
        for e,v,u in [('L',22,17),('M',26,19),('Q',32,23),('H',36,26)]:
            a,_,old = encode(t,r,e,declared=True)
            b,_,new = first(t,r,e)
            self.assertEqual((a,b),(v,u))
            self.assertEqual(old,(EXACT/f'{e}-declared.png').read_bytes())
            self.assertEqual(new,(EXACT/f'{e}-auto.png').read_bytes())

    def test_declared_cycles(self):
        from native_cycle import OUT as folder, SAMPLES as examples, routes
        from paired import declared
        from hanzi_bound import version
        for e,n,v,u in examples:
            t,r,a,d = routes(8,n)
            self.assertEqual((version(costs(a),e),version(costs(d),e)),(v,u))
            self.assertEqual(72*n-776,a[2].bits-d[2].bits)
            self.assertEqual(declared(t,r,2).bits,d[2].bits)
            x,p,small = encode(t,r,e,declared=True)
            self.assertEqual(x,u)
            self.assertEqual(small,(folder/f'{e}-{n}-best.png').read_bytes())
            self.assertTrue(all(page>0 for page,m,w in p.segments))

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
