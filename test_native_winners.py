"""Reconstruct the eight minimum-price inputs from the archive."""
from csv import DictReader
from unittest import TestCase
from zipfile import ZipFile

from emit import render,stream
from native_peak import route_peak
from native_winners import DATA,FILES,TARGETS,WIDE_COVER
from optimize import Plan,capacity


class WideWinners(TestCase):
    def test_scope(self):
        with DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),4)
        self.assertEqual(sum(int(r['winning_inputs']) for r in rows),8)
        for r in rows:
            v,e = int(r['aligned_version']),r['level']
            y = int(r['minimum_bits'])
            t = capacity(v-1,e)+1
            largest = max(27*y-11*x for x in range(t,capacity(v,e)+1) if (y-x)%4==0)
            self.assertLess(largest,WIDE_COVER)
            self.assertGreater(41360+16*54,largest)
        for v,e,y in [(40,'Q',6717),(37,'H',4997),(39,'H',5284)]:
            t = capacity(v-1,e)+1
            self.assertGreaterEqual(27*y-11*(t+(y-t)%4),WIDE_COVER)

    def test_prices_and_readers(self):
        with ZipFile(FILES) as z:
            self.assertEqual(len(z.namelist()),40)
            for (e,v),(u,y,x,n,m,num) in TARGETS.items():
                pairs = set()
                for i in range(1,num+1):
                    key = f'{e}-{v}-{i}'
                    text,h = z.read(key+'.txt').decode('utf8').splitlines()
                    raw = bytes.fromhex(h)
                    pairs.add((text,raw))
                    self.assertEqual((len(text),len(raw),text.count('·')),(n,2*n,m))
                    for label,k,bits,peak in (('aligned',v,x,0),('best',u,y,3)):
                        stem = key+'-'+label
                        rows = z.read(stem+'.segments').decode('ascii').splitlines()
                        parts = [(int(a),int(b),bytes.fromhex(w)) for a,b,w in map(str.split,rows)]
                        self.assertEqual(len(stream(k,parts)),bits)
                        self.assertTrue(capacity(k-1,e)<bits<=capacity(k,e))
                        self.assertEqual(route_peak(text,raw,Plan(bits,parts)),peak)
                        self.assertEqual(render(text,raw,e,k,parts),z.read(stem+'.png'))
                self.assertEqual(len(pairs),num)
