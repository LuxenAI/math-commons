"""Regression checks on the unrestricted dot bound and the two alphabets."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import unittest

from native_boundary import cases
from native_context import LEFT, RIGHT, S, START, certificate, grid
from native_five import case
from native_pair import encode
from native_peak import route_peak
from native_queue_bound import paired_floor
from native_run_grid import minimum, penalty
from optimize import capacity

ROOT = Path(__file__).resolve().parent


class NativeContext(unittest.TestCase):
    def test_proof_data(self):
        a,b,chars,labels,prefix = certificate()
        _,(c,),k,i = START
        self.assertEqual(chars[c][i]+labels[k,i,0],S*(43*b-45*a))
        self.assertEqual(set(prefix),set(range(369)))
        self.assertTrue(any(v[0]!=v[1] for v in chars.values()))

    def test_grid(self):
        with redirect_stdout(StringIO()) as result:
            grid()
        self.assertIn('1052 903',result.getvalue())
        for v,price,gap in [(39,9453,61),(40,9797,405)]:
            x = capacity(v-1,'L')+1
            self.assertEqual(price,paired_floor(x,391,1000,LEFT+RIGHT))
            self.assertEqual(price-capacity(24,'L'),gap)

    def test_boundary_images(self):
        for tag,t,r,v,u,x,y in cases():
            k,p,png = encode(t,r,'L',declared=True)
            self.assertEqual((k,p.bits,route_peak(t,r,p)),(u,y,3))
            self.assertEqual(x,capacity(v-1,'L')+1)
            self.assertEqual(png,(ROOT/'out/native-boundary'/f'{tag}-best.png').read_bytes())

    def test_full_five(self):
        t,r,s = case()
        v,p,png = encode(t,r,'L',declared=True)
        self.assertEqual((v,p.bits,route_peak(t,r,p)),(29,13006,5))
        self.assertEqual(p.segments,s)
        self.assertEqual(png,(ROOT/'out/native-five/best.png').read_bytes())
        v,p,png = encode(t,r,'L')
        self.assertTrue(all(e==0 for e,_,_ in p.segments))
        self.assertEqual((v,p.bits),(23,capacity(23,'L')))
        self.assertEqual(png,(ROOT/'out/native-automatic/five.png').read_bytes())

    def test_strict_drops(self):
        for level,v,u,y in [('M',36,30,10989),('Q',28,23,4914),('M',25,21,5713)]:
            x = capacity(v-1,level)+1
            self.assertEqual(minimum(x,43 if v>27 else 41,31 if u>=27 else 29),y)
            self.assertGreater(y,capacity(u,level))

    def test_strict_penalty(self):
        for b in (27,29,31):
            for delta in (-1,0,1):
                for d in (0,1,6,9,25):
                    # Brute-force the integer conditions, allowing every
                    # number of internal splits and every allocation.
                    o = 1-delta
                    expect = min(12*e+(b-15)*t+(3 if b==27 else 4)*h
                        for t in range(d+1) for h in range(t+1)
                        for e in range(1+t,80) if e+t>=33+o and
                        91*d+258*e+301*t+86*h>=11852+258*o)
                    self.assertEqual(penalty(b,delta,d),expect)


if __name__=='__main__':
    unittest.main()
