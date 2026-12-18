"""Check the strict price tests by maximizing aligned price at a fixed budget."""
from contextlib import redirect_stdout
from functools import cache
from io import StringIO
from unittest import TestCase

from native_strict_grid import MID,WIDE,capacity,grid,penalty,strict_minimum


@cache
def overhead(b,delta,d):
    # A direct upper limit on the optimal ECI count comes from t = 0.
    o = 1-delta
    best = 12*max(33,(MID-91*d+257)//258,(WIDE-91*d+300)//301)+12*o
    for e in range(31+o,best//12+1):
        for t in range(max(0,33+o-e),min(e-1,d)+1):
            # For a fixed number of splits charge the least possible Hanzi count.
            h = max(0,(MID-91*d-258*(e-o)-301*t+85)//86,
                    (WIDE-91*d-301*(e-o)-401*t+99)//100)
            if h<=t:
                best = min(best,12*e+(b-15)*t+4*h)
    return best


@cache
def invert(y,a,b):
    if y<(2200 if b==29 else 2296):
        return -1
    best = -1
    for side in (-1,0,1):
        for d in range(y//13+1):
            r = (y-13*d-2*side-overhead(b,side,d))//b
            r -= (r-side)%2
            if r>=1 and r+d>=68-side:
                best = max(best,a*r+2*side+13*d)
    return best


class StrictGrid(TestCase):
    def test_extra_cost(self):
        for b in (29,31):
            for side in (-1,0,1):
                for d in range(1820):
                    self.assertEqual(penalty(b,side,d,MID,WIDE),overhead(b,side,d))

    def test_all_destinations(self):
        with redirect_stdout(StringIO()):
            rows = grid()
        self.assertEqual(len(rows),160)
        total = survivors = 0
        for e,v,u,m,w in rows:
            a = 43 if v>27 else 41
            if v>10:
                x = capacity(v-1,e)+1
                for b,y in ((29,m),(31,w)):
                    if y is None:
                        continue
                    self.assertGreaterEqual(invert(y,a,b),x)
                    self.assertLess(invert(y-1,a,b),x)
            for j in range(1,v):
                total += 1
                possible = j>=10 and invert(capacity(j,e),a,29 if j<27 else 31)>=x
                self.assertEqual(possible,j>=u,(e,v,j))
                survivors += possible
        self.assertEqual((total,survivors),(3120,360))

    def test_boundary_cases(self):
        for e,v,u,gap in [('M',32,26,56),('M',37,31,121),('H',39,33,101),('H',40,34,84),
                      ('L',37,31,17),('Q',38,32,29),('Q',39,33,17),('Q',40,34,1)]:
            y = strict_minimum(capacity(v-1,e)+1,43,29 if u<27 else 31)
            self.assertEqual(y-capacity(u,e),gap)
