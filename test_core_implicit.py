"""Regression tests for the 83-scalar family and the marked lower bounds."""
from collections import Counter
from csv import DictReader
from unittest import TestCase

from core_double import implicit_possible
from core_encode import first, solve
from core_word_bounds import OPTIMA, ROOT
from core_word_examples import check, examples, first as version
from emit import stream
from optimize import capacity, band_of
from projection import js

OUT = ROOT/'out'


def load(path):
    t,h = path.read_text(encoding='utf8').splitlines()
    return t,bytes.fromhex(h)


class TestEuroShort(TestCase):
    def test_transitions(self):
        files = sorted((OUT/'core-implicit').glob('*.txt'))
        self.assertEqual(len(files),15)
        for path in files:
            level,old,new = path.stem.split('-')
            t,r = load(path)
            self.assertEqual((len(t),len(r)),(83,162))
            v,plan,png = first(t,r,level)
            self.assertEqual(v,int(new))
            self.assertEqual(png,path.with_name(path.stem+'-new.png').read_bytes())
            self.assertTrue(all(e==0 for e,m,w in plan.segments))
            for declared,vv,label in ((True,int(old),'old'),(False,v,'new')):
                p = solve(t,r,band_of(vv),declared_only=declared)
                segments = path.with_name(path.stem+'-'+label+'.segments').read_text().splitlines()
                self.assertEqual(p.segments,tuple((int(e),int(m),bytes.fromhex(w))
                                                for e,m,w in map(str.split,segments)))
                self.assertEqual(p.bits,len(stream(vv,p.segments)))
                self.assertLessEqual(p.bits,capacity(vv,level))
                prior = solve(t,r,band_of(vv-1),declared_only=declared)
                self.assertGreater(prior.bits,capacity(vv-1,level))
            self.assertIsNone(solve(t,r[:-1],1))
            self.assertIsNone(solve(t,r+b'X',1))
            self.assertIsNone(solve(t,b'X'+r[1:],1))

    def test_fits(self):
        prices = Counter()
        for row in (ROOT/'core_euro_fits.tsv').read_text(encoding='utf8').splitlines():
            t,h,d,_ = row.split('\t')
            r = bytes.fromhex(h)
            p = solve(t,r,1)
            self.assertEqual(p,solve(t,r,1,declared_only=True))
            self.assertEqual(p.bits,int(d))
            self.assertTrue(all(e for e,m,w in p.segments))
            prices[p.bits] += 1
        self.assertEqual(prices,{2720:3,2723:12,2725:3,2726:15,2727:13,2728:18})

    def test_native(self):
        for stem,bits in [('11-L-55',2559),('13-M-44',2639),('16-Q-55',2567),('18-Q-22',3161)]:
            i,e,_ = stem.split('-')
            t,r = load(OUT/'core-native'/(stem+'.txt'))
            v,p,png = first(t,r,e)
            self.assertEqual((v,p.bits),(int(i),bits))
            self.assertEqual(png,(OUT/'core-native'/(stem+'-best.png')).read_bytes())

    def test_marked(self):
        found = {}
        for target,bands,rows in examples():
            t,r,segments,costs = check(rows,target)
            for b in bands:
                self.assertNotIn((target,b),found)
                found[target,b] = costs[b]
        self.assertEqual(found,{(k,b):d for k,costs in OPTIMA.items() for b,d in enumerate(costs)})
        with (OUT/'core-word-examples'/'bounds.csv').open(encoding='utf8') as f:
            levels = {(row['scalar'],row['hex']):int(row['H']) for row in DictReader(f)}
        self.assertEqual(levels,{k:version(d,'H') for k,d in OPTIMA.items()})

    def test_reject_js_alone(self):
        t,r = load(OUT/'core-word-examples'/'ee82.txt')
        self.assertIsNotNone(js(t,r)['implicit'])
        self.assertFalse(implicit_possible(t,r))

    def test_cycles(self):
        from core_cycle import OUT as cycle, costs, first as minimum, sample
        cases = [('L',411,39,21637,6881),('M',285,38,15967,5243),
                 ('Q',171,37,10837,3761),('H',118,37,8452,3072)]
        for level,n,v,old,new in cases:
            stem = f'{level}-{n}'
            t,r = load(cycle/(stem+'.txt'))
            self.assertEqual((t,r),sample(n,1)[:2])
            self.assertEqual(tuple(minimum(x,level) for x in costs(n)),(v,20))
            self.assertEqual((costs(n)[0][2],costs(n)[1][1]),(old,new))
            u,p,png = first(t,r,level)
            self.assertEqual((u,p.bits),(20,new))
            self.assertEqual(png,(cycle/(stem+'-new.png')).read_bytes())
            with self.assertRaises(ValueError):
                first(t,r[:-1]+b'X',level)
            with self.assertRaises(ValueError):
                first('X'+t[1:],r,level)

    def test_suffix(self):
        from core_suffix import CASES, OUT as end, sample
        for e,(m,v,u) in CASES.items():
            t,r,a,z = sample(m,1)
            self.assertEqual(load(end/f'{e}-{m}.txt'),(t,r))
            k,plan,png = first(t,r,e)
            self.assertEqual((k,plan.segments),(u,z))
            self.assertEqual(png,(end/f'{e}-{m}-new.png').read_bytes())
            self.assertGreater(len(stream(v-1,a)),capacity(v-1,e))
            self.assertLessEqual(len(stream(v,a)),capacity(v,e))
            self.assertGreater(plan.bits,capacity(u-1,e))
            with self.assertRaises(ValueError):
                first(t,r[:-1]+b'X',e)
