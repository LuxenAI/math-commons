"""Fast regression checks for the peak-four certificate and direct encoder."""
from collections import Counter
from csv import DictReader
from pathlib import Path
import unittest

from core_encode import first, shortest_layouts, solve, table
from core_family import expand
from core_four_all import OUT, convolve
from core_four_curve import OUT as CURVE, OPTIMA
from core_four_fits import OUT as FITS
from emit import stream
from optimize import capacity
from paired import _search
from parallel_word import spellings


class FourTest(unittest.TestCase):
    def test_layouts(self):
        rows = shortest_layouts(4)
        prefix = tuple(table()[str(i)] for i in range(9))
        self.assertEqual(len(rows),3150)
        for i,(t,s) in enumerate(rows.items()):
            self.assertEqual(expand(s)[:9],prefix)
            r = b''.join(v[(i+j)%len(v)][-1] for j,v in enumerate(s))
            p = solve(t,r,1)
            self.assertEqual(b''.join(b for e,m,b in p.segments),r)
            self.assertEqual(_search(t,r,1,spellings=spellings).bits,p.bits)
            if i%25==0:
                for b,v in ((0,9),(2,27)):
                    q = solve(t,r,b)
                    self.assertEqual(_search(t,r,b,spellings=spellings).bits,q.bits)
                    self.assertEqual(len(stream(v,q.segments)),q.bits)
        self.assertIsNone(solve(t,r+b'!',1))
        self.assertIsNone(solve(t,r[:-1],1))

    def test_counts(self):
        counts,_ = convolve(shortest_layouts(4))
        with (OUT/'prices.csv').open(encoding='utf8') as f:
            reference = Counter({(int(x['bytes']),int(x['kanji_bits'])):int(x['inputs'])
                                 for x in DictReader(f)})
        self.assertEqual(counts,reference)
        self.assertEqual(counts.total(),284338080000)
        caps = [capacity(v,e) for v,e in zip((12,14,17,20),'LMQH',strict=True)]
        self.assertEqual(sum(c for (n,d),c in counts.items() if any(d<=k<d+9 for k in caps)),
                         51498657814)

    def test_fills(self):
        for v,e,n in zip((12,14,17,20),'LMQH',(160,160,160,167),strict=True):
            for spare in range(9):
                t,h = (OUT/f'{e}-{spare}.txt').read_text(encoding='utf8').splitlines()
                raw = bytes.fromhex(h)
                self.assertEqual(solve(t,raw,1).bits,capacity(v,e)-spare)
                if not spare:
                    qr,p,image = first(t,raw,e)
                    self.assertEqual((qr,p.bits,len(raw)),(v,capacity(v,e),n))
                    self.assertEqual(image,(OUT/f'{e}-0-kanji.png').read_bytes())

    def test_minima(self):
        folder = Path(__file__).resolve().parent/'out'/'core-four-price'
        for name,prices in [('outer',(2578,2764,2870)),('middle',(2598,2760,2874)),
                            ('short',(2604,2802,2904))]:
            t,h = (folder/f'{name}.txt').read_text(encoding='utf8').splitlines()
            self.assertEqual(tuple(solve(t,bytes.fromhex(h),b).bits for b in range(3)),prices)

    def test_peak_four_lengths(self):
        with (CURVE/'prices.csv').open(encoding='utf8') as f:
            prices = {(int(x['scalars']),int(x['bytes'])):
                      tuple(int(x[k]) for k in ('narrow','middle','wide')) for x in DictReader(f)}
        fits = sorted((n,r,p[1]) for (n,r),p in prices.items() if p[1]<=capacity(19,'H'))
        self.assertEqual(fits,[(86,171,2728),(86,172,2727)])
        for b in range(3):
            minima = [min(p[b] for (n,r),p in prices.items() if n==k) for k in range(84,89)]
            self.assertEqual(tuple(minima),OPTIMA[b])

    def test_all_19h(self):
        data = (FITS/'fits.tsv').read_text(encoding='utf8').splitlines()
        self.assertEqual(len(data),18)
        for line in data:
            t,h,a,d,b = line.split('\t')
            r = bytes.fromhex(h)
            for i,expected in enumerate(map(int,(a,d,b))):
                self.assertEqual(solve(t,r,i).bits,expected)
            self.assertIsNone(solve(t,r[:-1],1))
            self.assertEqual(_search(t,r,1,spellings=spellings).bits,int(d))
        for n in (171,172):
            t,h = (CURVE/f'{n}.txt').read_text(encoding='utf8').splitlines()
            qr,p,png = first(t,bytes.fromhex(h),'H')
            self.assertEqual((qr,p.bits),(19,2728-(n-171)))
            self.assertEqual(png,(CURVE/f'{n}-kanji.png').read_bytes())

if __name__=='__main__':
    unittest.main()
