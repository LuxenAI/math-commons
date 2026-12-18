"""Fast regression checks for length, capacity and isolated Byte rewrites."""
import unittest

from core_double import EVENT, DELTA, specimen, upgrade
from core_scale import maximum, price, version_band
from emit import stream
from optimize import capacity


class DoubleTest(unittest.TestCase):
    def test_isolation(self):
        a = (26,4,b'a')
        b = (20,4,b'a')
        changed = (20,8,EVENT[2])
        cases = [([],[]),([EVENT],[changed]),([a,EVENT,a],[a,changed,a]),
                 ([EVENT,b],[EVENT,b]),([b,EVENT],[b,EVENT]),
                 ([EVENT,EVENT],[EVENT,EVENT]),([changed],[changed]),
                 ([(26,4,EVENT[2])],[(26,4,EVENT[2])])]
        for before,after in cases:
            self.assertEqual(upgrade(before),after)
            self.assertEqual(upgrade(after),after)

    def test_finite_lengths(self):
        for b,v in enumerate((9,10,27)):
            for n in (*range(64,90),318,319):
                t,r,k = specimen(n,3,b)
                self.assertEqual(len(t),n)
                for mask in range(4):
                    s,u,plan = specimen(n,mask,b)
                    self.assertEqual((s,u,upgrade(plan)),(t,r,k))
                    target = price(b,n)+(2-mask.bit_count())*DELTA[b]
                    self.assertEqual(len(stream(v,plan)),target)
        with self.assertRaises(ValueError):
            price(1,63)

    def test_thresholds(self):
        gaps = {}
        for v in range(1,41):
            b = version_band(v)
            for level in 'LMQH':
                n = maximum(v,level)
                c = capacity(v,level)
                if n is None:
                    self.assertLess(c,price(b,64))
                    continue
                self.assertLessEqual(price(b,n),c)
                self.assertGreater(price(b,n+1),c)
                k = n
                while k>=64 and price(b,k)+2*DELTA[b]>c:
                    k -= 1
                self.assertGreaterEqual(k,64)
                gaps[v,level] = n-k
        self.assertEqual(len(gaps),113)
        self.assertEqual({k:v for k,v in gaps.items() if v!=2},{(11,'M'):1})


if __name__=='__main__':
    unittest.main()
