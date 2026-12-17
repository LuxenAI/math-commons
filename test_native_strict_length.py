"""Check all archived lengths and the six supporting inequalities per pair."""
from csv import DictReader
from itertools import groupby
from unittest import TestCase
from zipfile import ZipFile

from emit import stream
from native_pair import cells
from native_strict_length import OUT,SUPPORT,pairs
from optimize import band_of,capacity


class StrictLength(TestCase):
    def test_archive(self):
        targets = pairs()
        with (OUT/'native-strict-length.csv').open(encoding='ascii') as f:
            records = list(DictReader(f))
        self.assertEqual(len(records),97)
        reached = {}
        with ZipFile(OUT/'native-strict-length.zip') as archive:
            self.assertEqual(len(archive.namelist()),485)
            for row in records:
                e = row.pop('level')
                v,u,n,A,Y,old,price,X,lower,visits = map(int,row.values())
                self.assertEqual((u,old,price),targets[e,v])
                self.assertGreaterEqual(visits,n+1)
                self.assertLessEqual(n,old)
                self.assertGreaterEqual(Y,price)
                self.assertEqual(n==old,Y==price)
                stem = f'{e}-{v}'
                text,h = archive.read(stem+'.txt').decode('utf8').splitlines()
                raw = bytes.fromhex(h)
                self.assertEqual(len(text),n)
                self.assertNotIn('·',text)
                modes = [m for m,_,_ in cells(text,raw)]
                runs = [m for m,_ in groupby(modes)]
                self.assertGreaterEqual(n-len(runs),9)
                def aligned(band):
                    return 13*n+sum(24+2*band+4*(m==13) for m in runs)
                self.assertEqual(X,aligned(band_of(v-1)))
                self.assertEqual(A,aligned(band_of(v)))
                for label,k,bits in [('aligned',v,A),('best',u,Y)]:
                    parts = archive.read(f'{stem}-{label}.segments').decode('ascii').splitlines()
                    seg = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,parts)]
                    self.assertEqual(len(stream(k,seg)),bits)
                    self.assertEqual(b''.join(w for _,_,w in seg),raw)
                    self.assertTrue(archive.read(f'{stem}-{label}.png').startswith(b'\x89PNG'))
                x,y = capacity(v-1,e)+1,capacity(u,e)
                self.assertGreaterEqual(X,x)
                self.assertLessEqual(Y,y)
                bounds = SUPPORT[band_of(v-1),band_of(u)]
                for a,b,c,f in bounds:
                    self.assertGreaterEqual(a*Y-b*X+c*n,f)
                self.assertEqual(lower,max((f+b*x-a*y+c-1)//c for a,b,c,f in bounds if c))
                self.assertIn(n-lower,range(4))
                reached[e,v] = n
        self.assertEqual(reached.keys(),targets.keys())
        self.assertEqual([reached[k] for k in [('L',28),('M',29),('Q',36),('H',38),('L',40)]],
                         [286,229,246,212,536])
