"""Check the price table, all input pairs, the plateau rule and both endpoints."""
from collections import Counter
from csv import DictReader
from hashlib import sha256
from unittest import TestCase
from zipfile import ZipFile

from native_frontier import DATA,FILES,ORIGINAL,SUFFIXES,ceilings,targets
from native_peak import route_peak
from optimize import Plan,capacity
from emit import stream


class Frontier(TestCase):
    def setUp(self):
        self.limits = targets()
        with DATA.open(encoding='ascii') as f:
            self.rows = {(r['level'],int(r['aligned_version']),int(r['minimum_version'])):
                         (int(r['minimum_cells']),list(map(int,r['prices_by_limit'].split())))
                         for r in DictReader(f)}
        self.assertEqual(self.limits.keys(),self.rows.keys())

    def test_all_prices(self):
        self.assertEqual(sha256(DATA.read_bytes()).hexdigest(),
                         '4d9cadd51b4c213a71d0e99ef8d5205f344f8fa6b2b4ccdb6494e9d918316df0')
        changes = []
        top = loose = 0
        for key,(n,curve) in self.rows.items():
            e,v,u = key
            self.assertEqual((n,curve[0],n+len(curve)-1,curve[-1]),self.limits[key])
            for k,(a,b) in enumerate(zip(curve,curve[1:]),n+1):
                self.assertGreaterEqual(a,b)
                self.assertTrue(capacity(u-1,e)<b<=a<=capacity(u,e))
                changes.append((a-b,e,v,k))
                if a==curve[-1]:
                    continue
                top = max(top,ceilings(e,v,u,k,a-1)[0])
                m = a-1 if u<=26 else (15*(a-1)+13*k)//16
                loose = max(loose,(25+2*(v>=28))*k+m-capacity(v-1,e)-1)
        self.assertEqual((top,loose),(2425,2435))
        self.assertEqual(len(changes),641)
        self.assertEqual(sum(not delta for delta,*rest in changes),84)
        self.assertEqual(max(changes),(199,'H',21,89))
        self.assertEqual(self.rows['L',39,25],(498,[10196,10183,10170,10157,10157,10125,10124]))
        self.assertEqual(self.rows['L',40,26][1][-3:],[10477,10477,10475])

    def test_archived_points(self):
        expected = set()
        leads = Counter()
        with ZipFile(FILES) as z,ZipFile(ORIGINAL) as earlier:
            for (e,v,u),(n,curve) in self.rows.items():
                previous = None
                for k,y in enumerate(curve,n):
                    if previous==y:
                        continue
                    previous = y
                    stem = f'{e}-{v}-{k}'
                    for suffix in SUFFIXES:
                        expected.add(stem+suffix)
                        if k==n:
                            self.assertEqual(z.read(stem+suffix),earlier.read(f'{e}-{v}'+suffix))
                    t,h = z.read(stem+'.txt').decode().splitlines()
                    raw = bytes.fromhex(h)
                    self.assertEqual((len(t),len(raw)),(k,2*k))
                    for tag,version in [('aligned',v),('best',u)]:
                        lines = z.read(stem+'-'+tag+'.segments').decode().splitlines()
                        seg = [(int(a),int(b),bytes.fromhex(w)) for a,b,w in map(str.split,lines)]
                        self.assertEqual(b''.join(w for a,b,w in seg),raw)
                        price = len(stream(version,seg))
                        self.assertLessEqual(price,capacity(version,e))
                        peak = route_peak(t,raw,Plan(price,seg))
                        if tag=='aligned':
                            self.assertGreater(price-2*(v==27)*len(seg),capacity(v-1,e))
                            self.assertEqual(peak,0)
                        else:
                            self.assertEqual(price,y)
                            self.assertIn(peak,(1,2,3))
                            leads[peak] += 1
            self.assertEqual(sum(leads.values()),659)
            self.assertEqual(len(z.namelist()),3295)
            self.assertEqual(set(z.namelist()),expected)
