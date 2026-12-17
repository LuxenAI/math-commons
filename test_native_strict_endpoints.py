"""Invert the strict price relaxation at both sides of all 172 boundaries."""
import unittest

from native_strict_endpoints import SPLIT,capacity,minimum,sufficient


class StrictEndpoints(unittest.TestCase):
    def test_price_boundaries(self):
        count = 0
        for level in 'LMQH':
            for v in range(11,41):
                x = capacity(v-1,level)+1
                a = 43 if v>27 else 41
                for b in ((29,31) if v>27 else (29,)):
                    y = minimum(x,a,b)
                    self.assertLessEqual(sufficient(x,a,b,y-1),SPLIT,(level,v,b,y))
                    self.assertGreater(sufficient(x,a,b,y),SPLIT,(level,v,b,y))
                    count += 1
        self.assertEqual(count,172)

    def test_six(self):
        for level,v,cut,price in [('L',31,21617,10071),('L',32,26164,10651),
                                  ('L',38,20698,15523),('L',39,24301,16309),
                                  ('L',40,32469,16941),('M',38,20659,12213),
                                  ('M',39,22806,12847),('M',40,25178,13505)]:
            b = 29 if v<=32 else 31
            x = capacity(v-1,level)+1
            self.assertEqual(minimum(x,43,b),price)
            self.assertEqual(sufficient(x,43,b,capacity(v-6,level)),cut)


    def test_outside_lengths(self):
        from native_strict_endpoints import extra,spans
        # Build all outside endpoint patterns directly. An interval pays
        # one run per change in native mode, or may be empty.
        forms = [{(0,0)}]
        for q in range(1,162):
            one = {(c,c^(q%2)) for c in (0,1)}
            two = {(c+d,(c^(s%2))+(d^((q-s)%2)))
                   for s in range(1,q) for c in (0,1) for d in (0,1)}
            forms.append(one|two)
        for level,versions in [('L',(31,32,38,39,40)),('M',(38,39,40))]:
            for v in versions:
                b = 29 if v<=32 else 31
                x,y = capacity(v-1,level)+1,capacity(v-6,level)
                cap,n0,n1,r0,r1,limit = spans(x,b,y)
                most = (cap-18072-210)//91
                self.assertLessEqual(most,161)
                # Maximize X given each exact exterior length and endpoint type.
                anylen,exact,longer = ([-10**6]*(y+1) for _ in range(3))
                for L in range(most+1):
                    for q in range(int(L>0),L+1):
                        for c,g in forms[q]:
                            Y = 13*L+(b-1)*q+2*c-2*g
                            X = 13*L+30*q-30*c-2*g
                            anylen[Y] = max(anylen[Y],X)
                            if L==limit:
                                exact[Y] = max(exact[Y],X)
                            if L>limit:
                                longer[Y] = max(longer[Y],X)
                for arr in (anylen,exact,longer):
                    for Y in range(y):
                        arr[Y+1] = max(arr[Y],arr[Y+1])
                cells,runs = set(),set()
                hit = False
                for d in range(2,y//13):
                    for r in range(3,(y-13*d-2)//b+1,2):
                        n = r+d
                        if n<67:
                            continue
                        need = x-(43*r+13*d+2)
                        budget = y-(b*r+13*d+2+extra(b,0,d,(n+26)//100))
                        if budget<0:
                            break
                        if anylen[budget]>=need:
                            cells.add(n)
                            runs.add(r)
                            hit |= exact[budget]>=need
                            self.assertLess(longer[budget],need)
                self.assertTrue(hit)
                self.assertEqual((min(cells),max(cells),min(runs),max(runs)),(n0,n1,r0,r1))


if __name__=='__main__':
    unittest.main()
