"""Check optimal saving, last fitting lengths and archived segment lists."""
from csv import DictReader
from itertools import groupby
from unittest import TestCase,main
from zipfile import ZipFile

from emit import stream
from native_pair import cells
from native_saving_period import COST,DATA,FILES,last,limits
from native_strict_levels import TABLE,ARCHIVE
from optimize import capacity


def read(z,key,side):
    entries = z.read(f'{key}-{side}.segments').decode().splitlines()
    return [(int(a),int(m),bytes.fromhex(b)) for a,m,b in map(str.split,entries)]


class Multiplicity(TestCase):
    def test_all_residues(self):
        self.assertEqual(min(COST),1967)
        self.assertEqual(COST.index(1967),5)
        self.assertEqual([limits(n)[0] for n in range(79,84)],[-76,-38,-8,22,74])
        for n in range(83,1820):
            a,b = limits(n)
            self.assertEqual(limits(n+12),(a+300,b+516))
            self.assertEqual(a%2,0)
            self.assertEqual((b-n)%2,0)
        for e in 'LMQH':
            for r in range(12):
                n = last(r,e)
                sizes = [k for k in range(83,1820) if k%12==r and limits(k)[1]<=capacity(26,e)]
                self.assertEqual(max(sizes),n)
                self.assertGreater(limits(n+12)[1],capacity(26,e))

    def test_images(self):
        with DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        with ZipFile(FILES) as z:
            self.assertEqual(len(z.namelist()),240)
            keys = set()
            for row in rows:
                r,e,n = int(row['length_mod_12']),row['level'],int(row['last_length'])
                self.assertEqual(n%12,r)
                keys.add((r,e))
                key = f'{e}-{n}'
                text,h = z.read(key+'.txt').decode().splitlines()
                self.assertEqual(len(text),n)
                saving,x = limits(n)
                self.assertEqual((x,saving),(int(row['aligned_bits']),int(row['bits_saved'])))
                for side,name,bits in [('aligned','aligned_version',x),('best','minimum_version',x-saving)]:
                    plan = read(z,key,side)
                    v = int(row[name])
                    self.assertEqual(b''.join(b for a,m,b in plan),bytes.fromhex(h))
                    self.assertEqual(len(stream(v,plan)),bits)
                    self.assertTrue(capacity(v-1,e)<bits<=capacity(v,e))
            self.assertEqual(len(keys),48)

    def test_strict_levels(self):
        with TABLE.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),26)
        self.assertEqual(sum(int(r['inputs']) for r in rows),1801702146)
        expected = {'L':(104,5731248),'M':(103,1794527160),'Q':(101,29),'H':(103,455)}
        for level,(bill,count) in expected.items():
            chosen = [r for r in rows if r['level']==level]
            self.assertEqual(min(int(r['cells_plus_repeats']) for r in chosen),bill)
            self.assertEqual(sum(int(r['inputs']) for r in chosen
                                 if int(r['cells_plus_repeats'])==bill),count)
        self.assertEqual(sum(int(r['inputs']) for r in rows if r['hanzi_minus_kanji_runs']=='-1'),
                         38*6872**2)
        with ZipFile(ARCHIVE) as z:
            self.assertEqual(len(z.namelist()),50)
            for name in z.namelist():
                if not name.endswith('.txt'):
                    continue
                e,v,x = name[:-4].split('-')
                text,h = z.read(name).decode().splitlines()
                n = len(text)
                modes = [m for m,c,b in cells(text,bytes.fromhex(h))]
                d = n-len(list(groupby(modes)))
                candidates = [r for r in rows if r['level']==e and r['aligned_version']==v
                              and r['aligned_bits']==x]
                self.assertTrue(candidates)
                self.assertEqual({int(r['cells_plus_repeats']) for r in candidates},{n+d})
                y = min(int(r['minimum_shift_bits']) for r in candidates)
                for side,version,bits in [('aligned',int(v),int(x)),('best',int(v)-1,y)]:
                    plan = read(z,name[:-4],side)
                    self.assertEqual(b''.join(w for a,m,w in plan),bytes.fromhex(h))
                    self.assertEqual(len(stream(version,plan)),bits)
                    self.assertTrue(capacity(version-1,e)<bits<=capacity(version,e))


if __name__=='__main__':
    main()
