"""Small independent checks on the low-scoring walks and their PNGs."""
from collections import Counter
from csv import DictReader
from unittest import TestCase

from emit import render,stream
from native_peak import route_peak
from native_score import COUNTS,OUT,versions
from optimize import Plan,capacity


class ScoreChecks(TestCase):
    def test_scores(self):
        with (OUT/'prices.csv').open(encoding='ascii') as inp:
            rows = [tuple(map(int,r.values())) for r in DictReader(inp)]
        self.assertEqual(len(set(rows)),86)
        bins = Counter()
        for d,x,m,y,n,k in rows:
            self.assertEqual(5*y-2*x,d)
            self.assertTrue(13*n<=min(m,y) and m<=x<=capacity(40,'L'))
            self.assertEqual((x-n)%2+(m-n)%2+(y-n)%2,0)
            bins[d] += k
        self.assertEqual(bins,COUNTS)
        self.assertEqual(sum(bins.values()),127)
        for d,x,m,y,n in ((7287,2919,2803,2625,87),(7300,2760,2652,2564,84)):
            for t in range(39):
                self.assertIn((d,x+540*t,m+516*t,y+216*t,n+12*t,1),rows)
            self.assertGreater(x+540*39,capacity(40,'L'))
        for e,goal in zip('LMQH',(7280,7287,7280,7287)):
            drops = []
            for d,x,m,y,n,k in rows:
                if y<=capacity(26,e):
                    v,u = versions(x,m,y,e)
                    if u<v<=40:
                        drops.append((d,v,u))
            self.assertEqual(min(drops)[0],goal)
            self.assertEqual(min(d for d,v,u in drops if v>=27),7287)

    def test_images(self):
        for tag,e,v,u,x,y in [
            ('equal-a','L',11,11,2437,2465),('equal-b','L',11,11,2437,2465),
            ('bits','L',11,11,2588,2530),('L','L',12,11,2644,2556),
            ('Q','Q',17,16,2644,2556),('M','M',14,13,2803,2625),
            ('H','H',20,19,2803,2625),('wide-L','L',27,19,11559,6081)]:
            text,h = (OUT/f'{tag}.txt').read_text(encoding='utf8').splitlines()
            raw = bytes.fromhex(h)
            for label,k,price,lead in [('aligned',v,x,0),('shifted',u,y,3)]:
                img = OUT/f'{tag}-{label}.png'
                lines = img.with_suffix('.segments').read_text(encoding='ascii').splitlines()
                parts = tuple((int(a),int(b),bytes.fromhex(c)) for a,b,c
                              in (line.split() for line in lines))
                self.assertTrue(all(a for a,b,c in parts))
                self.assertEqual(len(stream(k,parts)),price)
                self.assertEqual(route_peak(text,raw,Plan(price,parts)),lead)
                self.assertEqual(render(text,raw,e,k,parts),img.read_bytes())
