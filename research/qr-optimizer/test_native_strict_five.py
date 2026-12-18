"""Check the strict lead-four family from both segments and changing repetitions."""
from csv import DictReader
from unittest import TestCase
from zipfile import ZipFile

from emit import render,stream
from native_exact import declared,shortest
from native_pair import cells
from native_peak import route_peak
from native_strict_five import EXAMPLES,OUT,check_cycle,inputs
from optimize import Plan,capacity


class StrictFour(TestCase):
    def test_images(self):
        with (OUT.parent/'native-strict-peak.csv').open(encoding='ascii') as f:
            limits = {(r['level'],int(r['aligned_version'])):int(r['minimum_bits'])
                      for r in DictReader(f)}
        with ZipFile(OUT.with_suffix('.zip')) as z:
            self.assertEqual(len(z.namelist()),60)
            for key,text,raw,data,rows in inputs():
                n,x,y,i,k,v,u = EXAMPLES[key]
                self.assertEqual(z.read(key+'.txt'),f'{text}\n{raw.hex()}\n'.encode('utf8'))
                self.assertEqual(len(data),n)
                self.assertEqual(check_cycle(rows,i,k),text[i:i+4])
                self.assertLess(y,limits[key[0],v])
                for label,ver,price,peak in [('aligned',v,x,0),('best',u,y,4)]:
                    stem = key+'-'+label
                    lines = z.read(stem+'.segments').decode('ascii').splitlines()
                    parts = [(int(a),int(b),bytes.fromhex(h)) for a,b,h in map(str.split,lines)]
                    self.assertEqual(len(stream(ver,parts)),price)
                    self.assertTrue(capacity(ver-1,key[0])<price<=capacity(ver,key[0]))
                    self.assertEqual(route_peak(text,raw,Plan(price,parts)),peak)
                    self.assertEqual(render(text,raw,key[0],ver,parts),z.read(stem+'.png'))

    def test_turns(self):
        checked = 0
        for key,_,_,_,rows in inputs():
            n,x,y,i,k,v,u = EXAMPLES[key]
            last = k+(capacity(40,'L')-x)//1488
            for t in range(1,last+1):
                path = rows[:i]+rows[i:i+36]*t+rows[i+36*k:]
                text = ''.join(c for c,_,_,_ in path)
                raw = b''.join(w for _,_,_,w in path)
                data = list(cells(text,raw))
                self.assertEqual(len(data),n+36*(t-k))
                self.assertEqual(shortest(text,data,2,aligned=True).bits,x+1488*(t-k))
                self.assertEqual(declared(text,data)[2].bits,y+1104*(t-k),(key,t))
                checked += 1
        self.assertEqual(checked,112)
