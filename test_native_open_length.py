"""Check the 102 pairs, their three-character lead and score ceilings."""
from collections import Counter
from csv import DictReader
from unittest import TestCase
from zipfile import ZipFile

from emit import stream
from native_open_length import DATA,FILES,ceilings,scope
from native_peak import route_peak
from optimize import Plan,capacity


class OpenLength(TestCase):
    def test_all_inputs(self):
        with DATA.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        self.assertEqual(len(rows),102)
        self.assertEqual(len({(r['level'],r['aligned_version']) for r in rows}),102)
        no_dot = set()
        saved = improved = 0
        scopes = Counter()
        with ZipFile(FILES) as z:
            self.assertEqual(len(set(z.namelist())),510)
            for r in rows:
                e = r['level']
                v,u,n,X,Y,old,bits,xprev = (int(r[k]) for k in (
                    'aligned_version','minimum_version','minimum_cells','aligned_bits',
                    'minimum_bits_at_minimum_cells','earlier_cells','minimum_bits_any_length',
                    'aligned_bits_at_previous_widths'))
                stem = f'{e}-{v}'
                t,h = z.read(stem+'.txt').decode('utf8').splitlines()
                raw = bytes.fromhex(h)
                self.assertEqual((len(t),len(raw)),(n,2*n))
                if '·' not in t:
                    no_dot.add(stem)
                self.assertGreater(xprev,capacity(v-1,e))
                for name,k,price in [('aligned',v,X),('best',u,Y)]:
                    rows2 = z.read(f'{stem}-{name}.segments').decode().splitlines()
                    seg = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,rows2)]
                    self.assertEqual(b''.join(w for _,_,w in seg),raw)
                    self.assertEqual(len(stream(k,seg)),price)
                    self.assertTrue(capacity(k-1,e)<price<=capacity(k,e))
                    self.assertTrue(z.read(f'{stem}-{name}.png').startswith(b'\x89PNG'))
                    peak = route_peak(t,raw,Plan(price,seg))
                    if name=='aligned':
                        self.assertEqual(peak,0)
                        self.assertEqual(xprev,X-2*len(seg)*(v==27))
                    else:
                        self.assertIn(peak,(1,2,3))
                self.assertLessEqual(n,old)
                self.assertGreaterEqual(Y,bits)
                saved += old-n
                improved += n<old
                a = ceilings(e,v,u,n-1,capacity(u,e))
                b = ceilings(e,v,u,n,Y-1)
                self.assertEqual((a[0],b[0]),(int(r['shorter_B_ceiling']),int(r['cheaper_B_ceiling'])))
                self.assertLessEqual(max(a[0],b[0]),2400)
                joint = 'any' if scope(a,e,v,u,n-1,capacity(u,e))==scope(b,e,v,u,n,Y-1)=='any' else '3'
                self.assertEqual((scope(a,e,v,u,n-1,capacity(u,e)),joint),(r['length_lead_cap'],r['joint_lead_cap']))
                scopes[scope(a,e,v,u,n-1,capacity(u,e)),joint] += 1
        self.assertEqual(no_dot,{'L-13','M-15','Q-18'})
        self.assertEqual((saved,improved),(641,96))
        self.assertEqual(scopes,{('any','any'):63,('any','3'):1,('3','3'):38})

    def test_ceiling_arithmetic(self):
        # Sweep possible wide aligned prices, and for wide competitors
        # every possible segment count at the two comparison budgets.
        with DATA.open(encoding='ascii') as f:
            for row in DictReader(f):
                e = row['level']
                v,u,n,y = (int(row[k]) for k in ('aligned_version','minimum_version',
                           'minimum_cells','minimum_bits_at_minimum_cells'))
                x = capacity(v-1,e)+1
                for size,budget in [(n-1,capacity(u,e)),(n,y-1)]:
                    gain,a,d,w = ceilings(e,v,u,size,budget)
                    middle = budget
                    if u>=27:
                        middle = max(min(budget,13*size+32*s)-2*s for s in range(32,size+1))
                        self.assertGreaterEqual(w,27*budget-11*x)
                    first = x
                    if v<=27:
                        first += 2*next(r for r in range(1,size+1) if 13*size+30*r>=x)
                    self.assertGreaterEqual(d,5*middle-2*first)
                    lower = min(z-2*min(size,(middle+8*z-1373)//373) for z in range(first,45*size+1))
                    if v<=27:
                        lower = max(lower,x)
                    self.assertGreaterEqual(gain,25*size+middle-lower)
                    self.assertGreaterEqual(a,43*middle-18*lower)
