"""End-to-end checks for fixed-byte reductions and capacity boundaries."""
from pathlib import Path
import unittest

import native_dot
import native_limit
import native_peak
from hanzi_bound import version
from native_exact import shortest
from native_pair import cells, encode


class Peaks(unittest.TestCase):
    def pair(self,t,r,e,v,u,stem):
        data = list(cells(t,r))
        prices = tuple(shortest(t,data,b,aligned=True).bits for b in range(3))
        self.assertEqual(version(prices,e),v)
        k,p,png = encode(t,r,e,declared=True)
        self.assertEqual(k,u)
        self.assertEqual(png,Path(str(stem)+'-best.png').read_bytes())
        self.assertTrue(all(a>0 for a,m,w in p.segments))
        return prices,p

    def test_area(self):
        for tag,e,n,change,v,u in native_peak.EXAMPLES:
            key = native_peak.OUT/f'{e}-{tag}'
            t,r = native_peak.frame(n,change)
            self.assertEqual(key.with_suffix('.txt').read_text(encoding='utf8').splitlines(),[t,r.hex()])
            prices,p = self.pair(t,r,e,v,u,key)
            self.assertEqual(native_peak.route_peak(t,r,p),2)
            if tag=='fill':
                self.assertEqual((prices[2],p.bits),(13880,10960))

    def test_threshold(self):
        for n in (85,89):
            key = native_limit.OUT/f'M-{n}'
            t,h = key.with_suffix('.txt').read_text(encoding='utf8').splitlines()
            raw = bytes.fromhex(h)
            data = list(cells(t,raw))
            self.assertEqual(len(data),n)
            if n==85:
                self.pair(t,raw,'M',15,14,key)
            savings = []
            for b in range(3):
                x = shortest(t,data,b,aligned=True)
                y = shortest(t,data,b)
                self.assertEqual(native_peak.route_peak(t,raw,y),2)
                savings.append(x.bits-y.bits)
            self.assertEqual(savings,[2,16,8] if n==85 else [48,66,60])

    def test_dot(self):
        for e,n,extra,v,u,x,y in native_dot.SAMPLES:
            t,r,branches = native_dot.plans(n,extra)
            prices,p = self.pair(t,r,e,v,u,native_dot.OUT/e)
            self.assertEqual((prices[2],p.bits),(x,y))
            self.assertEqual(native_peak.route_peak(t,r,p),3)
            self.assertEqual(p,branches[1][native_peak.band_of(u)])

    def test_unrestricted_alternatives(self):
        # Reducing the price inside a declared branch is distinct from
        # allowing automatic native mode throughout.
        t,r = native_peak.frame(25,'double')
        v,p,_ = encode(t,r,'L')
        self.assertLess(v,24)
        self.assertTrue(all(e==0 for e,m,w in p.segments))


if __name__=='__main__':
    unittest.main()
