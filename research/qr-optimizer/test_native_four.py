"""Closed shifts, complete QR fits and capacity checks at higher lead."""
from contextlib import redirect_stdout
from io import StringIO
import unittest

from native_even import cycle, follow, gain, graph, sample, OUT
from native_exact import shortest
from native_four import grid
from native_four_short import OUT as SHORT
from native_lift import build, tariffs
from native_pair import cells, encode
from native_peak import route_peak
from native_unbounded import EMPTY, OPEN, ceilings, cost, neighbors, rules
from optimize import capacity


class HigherLead(unittest.TestCase):
    def test_four(self):
        start,period,end = sample()
        q = follow(start)
        self.assertEqual(cycle(q),period)
        self.assertEqual(gain(period),384)
        self.assertEqual(follow(period,q),q)
        self.assertEqual(follow(end,q),'')
        rows = start+period*9+end
        t = ''.join(c for c,e,m,w in rows)
        r = b''.join(w for c,e,m,w in rows)
        self.assertEqual([t,r.hex()],(OUT/'input.txt').read_text(encoding='utf8').splitlines())
        self.assertNotIn('·',t)
        v,plan,png = encode(t,r,'L',declared=True)
        self.assertEqual((v,plan.bits,route_peak(t,r,plan)),(39,22283,4))
        self.assertEqual(png,(OUT/'best.png').read_bytes())
        self.assertEqual(shortest(t,list(cells(t,r)),2,aligned=True).bits,22547)

    def test_short(self):
        t,h = (SHORT/'input.txt').read_text(encoding='utf8').splitlines()
        r = bytes.fromhex(h)
        v,plan,png = encode(t,r,'L',declared=True)
        self.assertEqual((len(t),v,plan.bits),(81,10,2091))
        self.assertEqual(png,(SHORT/'aligned.png').read_bytes())
        self.assertGreater(2777,capacity(11,'L'))
        self.assertLessEqual(2777,capacity(12,'L'))

    def test_parity(self):
        with redirect_stdout(StringIO()):
            words = graph()
        for q in (5,6,7,8):
            rows,start,n,saved = build(words,q,2)
            self.assertGreater(len(rows),start+n)
            k = 4*q if q%2 else 2*q
            self.assertEqual(saved*(k+1),12*k*n)
            tariffs(rows)

    def test_unbounded_reverse(self):
        # Equal-input and expanding rules, two UTF-8 rules, and a forbidden dot.
        local = [(0,177,0,177,29,13,b''),(0,177,0,178+(179<<16),15,13,b''),
                 (0,177,1,0,26,8,b''),(1,0,0,0,26,13,b''),
                 (0,177,0,183,15,13,b'')]
        front,back = rules(local)
        steps = list(neighbors(front,OPEN,False))
        self.assertEqual(len(steps),3)
        for v in steps:
            self.assertIn((*OPEN[:2],*v[2:]),neighbors(back,v,True))
        self.assertEqual(list(neighbors(back,EMPTY,True)),[(1,(),26,13)])
        self.assertEqual(cost(EMPTY,steps[2],(91,258,301)),0)
        self.assertEqual(cost(OPEN,steps[0],(91,258,301)),650)

    def test_grid(self):
        self.assertEqual((capacity(39,'L'),capacity(25,'L')),(22496,10208))
        with redirect_stdout(StringIO()) as out:
            grid()
            ceilings()
        self.assertEqual(out.getvalue().count('maximum drop 6'),4)


if __name__=='__main__':
    unittest.main()
