"""Check all 233 tie entries against their scopes, segments and earlier examples."""
from collections import Counter
from csv import DictReader
from unittest import TestCase
from zipfile import ZipFile

from emit import stream
from native_peak import route_peak
from native_ties import ARCHIVE,DATA,FILES
from optimize import Plan,capacity


class Ties(TestCase):
    def test_archives(self):
        with DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),102)
        self.assertEqual(Counter(r['lead_cap'] for r in rows),{'any':79,'3':1,'4':22})
        self.assertEqual(Counter(int(r['winning_inputs']) for r in rows),{1:52,2:21,3:2,4:14,5:9,8:4})
        distinct = set()
        smaller = []
        with ZipFile(ARCHIVE) as old,ZipFile(FILES) as z:
            self.assertEqual(len(set(z.namelist())),1165)
            for r in rows:
                e,v,u = r['level'],int(r['aligned_version']),int(r['minimum_version'])
                key = f'{e}-{v}'
                n,p = int(r['winning_inputs']),int(r['earlier_index'])
                self.assertEqual(old.read(key+'.txt'),z.read(f'{key}-{p}.txt'))
                seen = set()
                sizes,dots = [],[]
                for i in range(1,n+1):
                    stem = f'{key}-{i}'
                    data = z.read(stem+'.txt')
                    text,h = data.decode('utf8').splitlines()
                    raw = bytes.fromhex(h)
                    self.assertEqual(len(raw),2*len(text))
                    sizes.append(len(text))
                    dots.append(text.count('·'))
                    seen.add(data)
                    for label,k,lead in [('aligned',v,0),('best',u,3)]:
                        name = stem+'-'+label
                        lines = z.read(name+'.segments').decode('ascii').splitlines()
                        seg = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,lines)]
                        self.assertEqual(b''.join(w for _,_,w in seg),raw)
                        y = len(stream(k,seg))
                        self.assertTrue(capacity(k-1,e)<y<=capacity(k,e))
                        self.assertEqual(route_peak(text,raw,Plan(y,seg)),lead)
                        if lead:
                            self.assertEqual(y,int(r['minimum_bits']))
                        self.assertTrue(z.read(name+'.png').startswith(b'\x89PNG'))
                self.assertEqual(len(seen),n)
                distinct.update(seen)
                self.assertEqual(sizes,sorted(sizes))
                self.assertGreaterEqual(min(dots),10)
                self.assertEqual((sizes[0],sizes[-1],min(dots),max(dots)),tuple(
                    int(r[t]) for t in ('shortest_cells','longest_cells','fewest_dots','most_dots')))
                if sizes[0]<sizes[p-1]:
                    smaller.append((key,sizes[p-1],sizes[0]))
        self.assertEqual(len(distinct),220)
        self.assertEqual(smaller,[('H-35',195,193),('Q-35',243,241)])
