"""Regression checks for complete prices, intervals and cyclic ratios."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
import unittest

from native_caps import ceilings, margin
from native_close import alphabet, build
from native_odd import case, OUT
from native_pair import encode
from native_parity import ratio, witness
from native_peak import route_peak
from native_queue_bound import combine, join, paired_floor, weights, SCALE
from native_three import RULES


class NativeCaps(unittest.TestCase):
    def test_boundaries(self):
        with redirect_stdout(StringIO()) as out:
            ceilings()
        self.assertIn('2044',out.getvalue())
        self.assertEqual(margin('Q',37,25),1)
        self.assertEqual(margin('H',38,27),1)
        self.assertEqual(margin('L',40,25),1009)
        self.assertEqual(margin('M',40,26),33)

    def test_paired_floor(self):
        self.assertEqual(paired_floor(22497,143,463,510000),8051)
        self.assertEqual(paired_floor(22497,2,5,7055),10411)
        for start in (6,7,8,9):
            for bound in range(130):
                expect = min(y for x in range(start,30) for y in range(x%2,40,2)
                             if 5*y-2*x>=bound)
                self.assertEqual(paired_floor(start,2,5,bound),expect)

    def test_periods(self):
        for q in (1,2,3,4,5,65,66):
            witness(q)
        for i,j in RULES:
            self.assertEqual(ratio(2,i,j),ratio(66,i,j))
            self.assertGreater(ratio(65,i,j),ratio(2,i,j))
            self.assertGreater(ratio(3,i,j),ratio(65,i,j))
        self.assertEqual(ratio(3,2,1),Fraction(49,103))

    def test_finite_image(self):
        text,raw,_ = case()
        self.assertEqual((len(text),len(raw)),(657,1314))
        self.assertEqual((OUT/'input.txt').read_text(encoding='utf8').splitlines(),[text,raw.hex()])
        v,plan,png = encode(text,raw,'L',declared=True)
        self.assertEqual((v,plan.bits,route_peak(text,raw,plan)),(32,15553,4))
        self.assertEqual(png,(OUT/'best.png').read_bytes())

    def test_closure(self):
        with redirect_stdout(StringIO()):
            words = alphabet()
        for q in (1,2,3,6):
            rows,a,b,peak = build(words,q)
            double,c,d,peak2 = build(words,q,2)
            self.assertEqual((c,d-c,peak2),(a,2*(b-a),peak))
            self.assertEqual(double,rows[:b]+rows[a:])

    def test_joins(self):
        values,labels = weights()
        self.assertIn(177,values)
        for a in labels:
            for b in labels:
                self.assertEqual(join(a,b),join(b,a))
        self.assertEqual(combine((30,30),(30,31)),((30,30),SCALE*13*(463-143)))
        self.assertEqual(combine((30,31),(30,29))[0],(30,29))
        self.assertEqual(combine((30,29),(30,30))[1],SCALE*(463*13-143*45))


if __name__=='__main__':
    unittest.main()
