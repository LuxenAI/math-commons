"""Reprice the strict frontier archive without the search implementation."""
from csv import DictReader
from fractions import Fraction
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from hanzi_bound import version
from native_exact import declared
from native_pair import cells,plans
from native_peak import route_peak
from native_strict_peak import OUT,SAMPLES
from optimize import band_of
from emit import stream


class StrictPeak(TestCase):
    def test_archive(self):
        with (OUT/'native-strict-peak.csv').open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),160)
        self.assertEqual({(r['level'],int(r['aligned_version'])) for r in rows},
                         {(e,v) for e in 'LMQH' for v in range(1,41)})
        records = {}
        with ZipFile(OUT/'native-strict-peak.zip') as z:
            self.assertEqual(len(z.namelist()),800)
            for r in rows:
                e = r['level']
                v,n,x,u,y = map(int,[r[k] for k in ('aligned_version','cells','aligned_bits',
                                                      'minimum_version','minimum_bits')])
                text,h = z.read(f'{e}-{v}.txt').decode('utf8').splitlines()
                self.assertEqual(len(text),n)
                self.assertNotIn('·',text)
                raw = bytes.fromhex(h)
                with patch('native_pair.needs_search',return_value=False):
                    _,baseline = plans(text,raw)
                best = declared(text,list(cells(text,raw)))
                for label,costs,k,bits in (('aligned',baseline,v,x),('best',best,u,y)):
                    self.assertEqual(version([p.bits for p in costs],e),k)
                    plan = costs[band_of(k)]
                    self.assertEqual(plan.bits,bits)
                    self.assertLessEqual(route_peak(text,raw,plan),2)
                    parts = z.read(f'{e}-{v}-{label}.segments').decode('ascii').splitlines()
                    seg = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,parts)]
                    self.assertEqual(len(stream(k,seg)),bits)
                    self.assertEqual(b''.join(w for a,m,w in seg),raw)
                    self.assertTrue(z.read(f'{e}-{v}-{label}.png').startswith(b'\x89PNG'))
                if (e,v) in SAMPLES:
                    self.assertEqual(y,SAMPLES[e,v])
                records.setdefault(e,[]).append((Fraction(4*u+17,4*v+17),v,u))
        for e,v,u,d in [('L',28,24,5),('M',29,25,4),('Q',36,32,4),('H',38,34,4)]:
            self.assertEqual(min(records[e])[1:],(v,u))
            self.assertEqual(max(i-j for _,i,j in records[e]),d)
