"""Fast checks of the 84-scalar witness and byte/bit tradeoff."""
from csv import DictReader
from hashlib import sha256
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

    def test_minimum_raw(self):
        from core_triple_151 import DIGEST,OUT
        data = (OUT/'pairs.tsv').read_bytes()
        self.assertEqual(sha256(data).hexdigest(),DIGEST)
        rows = [s.split('\t') for s in data.decode().splitlines()]
        self.assertEqual(len(rows),162)
        self.assertEqual(len({(t,h) for t,h,*_ in rows}),162)
        self.assertEqual({(len(t),len(bytes.fromhex(h))) for t,h,*_ in rows},{(78,151)})
        self.assertEqual(sum(int(d)==capacity(11,'L') for t,h,a,d,b in rows),8)

    def test_shortest_pairs(self):
        from core_triple_short import OUT
        from paired import _search
        from parallel_word import spellings
        with (OUT/'prices.csv').open(encoding='utf8') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),2592)
        self.assertEqual(len({row['text'] for row in rows}),60)
        for row in rows:
            t,r = row['text'],bytes.fromhex(row['raw_hex'])
            for b,key in enumerate(('narrow','middle','wide')):
                self.assertEqual(core_encode.solve(t,r,b).bits,int(row[key]))
            self.assertEqual(_search(t,r,1,spellings=spellings).bits,int(row['middle']))
        self.assertIsNone(core_encode.solve(t,r[:-1],0))
        self.assertIsNone(core_encode.solve(t,r+b'!',1))
        self.assertIsNone(core_encode.solve(t[:-1]+'!',r,2))

    def test_shortest_fills(self):
        from core_triple_short import OUT
        for level,v,n in [('L',11,151),('M',13,151),('Q',16,152)]:
            text,h = (OUT/f'{level}-0.txt').read_text(encoding='utf8').splitlines()
            raw = bytes.fromhex(h)
            qr,plan,image = core_encode.first(text,raw,level)
            self.assertEqual((qr,plan.bits,len(raw)),(v,capacity(v,level),n))
            self.assertEqual(image,(OUT/f'{level}-0-kanji.png').read_bytes())

    def test_raw_limits(self):
        from core_triple_caps import OUT,STEPS
        with (OUT/'caps.csv').open() as f:
            rows = list(DictReader(f))
        self.assertEqual([int(r['byte_cap']) for r in rows],list(range(151,175)))
        for row in rows:
            r = int(row['byte_cap'])
            least = min(int(row[f'n{n}']) for n in range(78,90) if row[f'n{n}'])
            self.assertEqual(least,STEPS[max(x for x in STEPS if x<=r)])
            self.assertLessEqual(least,int(row['other_floor']))
            self.assertEqual(least,int(row['minimum_bits']))

    def test_complete_family(self):
        from core_triple_all import OUT
        total = saved = 0
        with (OUT/'prices.csv').open() as f:
            for row in DictReader(f):
                n,d = int(row['inputs']),int(row['middle'])
                total += n
                if any(d<=cap<d+9 for cap in (2592,2672,2600,2504,2728)):
                    saved += n
        self.assertEqual((total,saved),(257298363,32498414))
        for stem in ['11-L','13-M','16-Q','18-H','19-H']:
            text,h = (OUT/(stem+'.txt')).read_text(encoding='utf8').splitlines()
            self.assertEqual(core_encode.solve(text,bytes.fromhex(h),1).bits,
                             capacity(int(stem[:2]),stem[-1]))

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
