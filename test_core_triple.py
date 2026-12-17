"""Fast checks of the 84-scalar witness and byte/bit tradeoff."""
import unittest

from core_double import upgrade
from core_scale import plan
from core_triple_curve import MARK, optimum
from emit import stream
from optimize import capacity


class TripleTest(unittest.TestCase):
    def pair(self,indices=()):
        path = optimum()
        for i in indices:
            self.assertEqual(path[i][0],'”')
            path[i] = ('”',15,4,b'\xa1')
        self.assertEqual(path[8],MARK)
        t,r,k = plan(path)
        path[8] = ('∥',20,4,MARK[-1])
        u,s,b = plan(path)
        self.assertEqual((t,r,k),(u,s,upgrade(b)))
        self.assertEqual(len(t),84)
        self.assertEqual(len(r),168-len(indices))
        for v,delta in ((9,3),(18,9),(27,7)):
            self.assertEqual(len(stream(v,b))-len(stream(v,k)),delta)
        return t,r,len(stream(18,k)),len(stream(18,b))

    def test_weighted_equality(self):
        t,r,d,_ = self.pair()
        self.assertEqual(d,2429)
        self.assertEqual(d+12*(len(r)-len(t)),3437)

    def test_one_more_version(self):
        t,r,k,b = self.pair((19,23,30))
        self.assertEqual((len(r),k,b),(165,2498,2507))
        self.assertEqual(capacity(18,'H')-k,6)
        self.assertEqual(b-capacity(18,'H'),3)
        base,raw,*_ = self.pair()
        self.assertEqual(base,t)
        self.assertNotEqual(raw,r)


if __name__=='__main__':
    unittest.main()
