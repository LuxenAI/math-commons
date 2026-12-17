"""Recheck the repeat-count transfer using independent integer enumeration."""
from csv import DictReader
from fractions import Fraction
from unittest import TestCase
from zipfile import ZipFile

from emit import stream
from native_pair import cells
from native_strict_repeats import DATA, EXAMPLES, FILES, OUT, floor8, length_floor
from native_tuned import follow
from optimize import capacity


class RepeatCheck(TestCase):
    def test_examples(self):
        with ZipFile(FILES) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),30)
            for n,v,u,y in EXAMPLES:
                text,h = z.read(f'L-{n}.txt').decode('utf8').splitlines()
                raw = bytes.fromhex(h)
                self.assertEqual((len(text),len(raw)),(n,2*n))
                self.assertNotIn('·',text)
                trace = list(cells(text,raw))
                self.assertEqual(sum(x[0]==y[0] for x,y in zip(trace,trace[1:])),8)
                x = 13*n+sum(28+4*(m==13) for i,(m,c,w) in enumerate(trace)
                             if not i or trace[i-1][0]!=m)
                self.assertEqual(x,43*n-238)
                for name,k,bits,peak in (('aligned',v,x,0),('best',u,y,3)):
                    key = f'L-{n}-{name}'
                    seg = [(int(e),int(m),bytes.fromhex(w)) for e,m,w in
                           (row.split() for row in z.read(key+'.segments').decode('ascii').splitlines())]
                    self.assertEqual(b''.join(w for e,m,w in seg),raw)
                    self.assertEqual(len(stream(k,seg)),bits)
                    self.assertTrue(capacity(k-1,'L')<bits<=capacity(k,'L'))
                    self.assertTrue(z.read(key+'.png').startswith(b'\x89PNG'))
                    assignments = [(e,m) for e,m,w in seg for _ in range(len(w)//2)]
                    walk = [(c,e,m,w) for (m,c,w),(e,p) in zip(trace,assignments,strict=True)
                            if p==m]
                    self.assertEqual(len(walk),n)
                    self.assertEqual(follow(walk),('',peak))

    def test_all_destinations(self):
        # Maximize the aligned price at each budget after both supporting
        # inequalities. A narrow destination cannot hold 317 payload cells.
        for e in 'LMQH':
            self.assertLess(capacity(9,e),13*317)
            for u in range(10,40):
                b = 2 if u<27 else 0
                y = capacity(u,e)
                legal = [n for n in range(317,1820)
                         if 12625<=y+b*n and (34-b)*n+1827<=y and (35-b)*n+1478<=y]
                for v in range(u+1,41):
                    a = 41 if v<=27 else 43
                    x = max((a*(n-8)+13*8+2 for n in legal),default=0)
                    possible = x>capacity(v-1,e)
                    self.assertEqual(possible,floor8(v,u,e)<=y)
                    if possible:
                        self.assertLessEqual(v-u,3)
                        if v-u==3:
                            self.assertEqual(e,'L')
                            self.assertGreaterEqual(v,38)
                        self.assertGreaterEqual(Fraction(17+4*u,17+4*v),Fraction(157,169))

    def test_lengths(self):
        with (OUT/'native-strict-length.csv').open(encoding='ascii') as f:
            lengths = {(r['level'],int(r['aligned_version']),int(r['minimum_version'])):
                       int(r['minimum_cells']) for r in DictReader(f)}
        with DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),97)
        count = 0
        for row in rows:
            e = row['level']
            v,u = int(row['aligned_version']),int(row['destination_version'])
            n = lengths.pop((e,v,u))
            self.assertEqual(n,int(row['minimum_cells_lead_two']))
            self.assertGreaterEqual(int(row['eight_repeat_bit_miss']),645)
            a = 41 if v<=27 else 43
            for d in (5,8,9):
                first = next(m for m in range(d+1,1820)
                             if 13*d+a*(m-d)+2>capacity(v-1,e))
                self.assertEqual(first,length_floor(v,e,d))
            self.assertEqual(int(row['length_floor_lead_three']),first)
            self.assertLessEqual(first,n)
            count += int(first==n)
        self.assertFalse(lengths)
        self.assertEqual(count,64)
