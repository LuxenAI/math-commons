"""Fast checks of the 84-scalar witness and byte/bit tradeoff."""
import unittest

import core_encode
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

    def test_direct(self):
        base = optimum()
        t,raw,_ = plan(base)
        rows = core_encode.layout(t)
        for i,row in enumerate(rows):
            for word in row:
                path = base.copy()
                path[i] = word
                text,r,segs = plan(path)
                for b,v in enumerate((9,18,27)):
                    direct = core_encode.solve(text,r,b)
                    self.assertIsNotNone(direct)
                    self.assertEqual(r,b''.join(w for _,_,w in direct.segments))
                    self.assertEqual(direct.bits,len(stream(v,direct.segments)))
                    self.assertLessEqual(direct.bits,len(stream(v,segs)))
        for text,r in [(t,raw[:-1]),(t,raw+b'!'),(t,raw.replace(MARK[-1],b'??')),
                       ('!'+t[1:],raw),(t,b'')]:
            self.assertIsNone(core_encode.solve(text,r,1))

    def test_all_crossings(self):
        from core_triple_fill import LEVELS,OUT
        for level,version in LEVELS.items():
            for spare in range(9):
                text,data = (OUT/f'{level}-{spare}.txt').read_text(encoding='utf8').splitlines()
                raw = bytes.fromhex(data)
                direct = core_encode.solve(text,raw,1)
                self.assertEqual(direct.bits,capacity(version,level)-spare)
                if not spare:
                    v,plan,png = core_encode.first(text,raw,level)
                    self.assertEqual((v,plan),(version,direct))
                    self.assertTrue(png.startswith(b'\x89PNG'))

    def test_reference_prices(self):
        from core_triple_fill import OUT
        from core_triple_weight import OUT as limited
        from paired import _search
        from parallel_word import spellings
        paths = [*OUT.glob('*.txt'),*(limited/f'{n}.txt' for n in range(165,169))]
        cases = set()
        for path in paths:
            text,h = path.read_text(encoding='utf8').splitlines()
            cases.add((text,bytes.fromhex(h)))
        self.assertEqual(len(cases),39)
        for text,raw in sorted(cases):
            for b in range(3):
                reference = _search(text,raw,b,spellings=spellings)
                self.assertEqual(core_encode.solve(text,raw,b).bits,reference.bits)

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
