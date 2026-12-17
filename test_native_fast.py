"""Proof and optimizer regression tests on all three count widths."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from native_atlas import load
from native_carry import certificate, LEFT, RIGHT
from native_exact import declared
from native_fast import full, extend, witness, width_grid
from native_narrow import step, RATES
from native_pair import cells, plans, MIN_SHIFT, SHIFT_FLOOR


class NativeFast(TestCase):
    def test_exact_fill(self):
        with patch('native_exact.declared',side_effect=AssertionError('slow path')):
            for text,raw in (full(),witness(),extend(witness(),'漢'*120,'汉'*440)):
                a,d = plans(text,raw)
                old = declared(text,list(cells(text,raw)))
                self.assertEqual([p.bits for p in d],[p.bits for p in old])
                if len(text)==89:
                    self.assertEqual([p.bits for p in d],[1856,1915,1969])
                    self.assertEqual([p.bits for p in a],[1537,1591,1645])
        self.assertEqual(len(witness()[0]),MIN_SHIFT)

    def test_fallback(self):
        text,raw = extend(witness(),'','漢汉'*26+'亥')
        with patch('native_exact.declared',wraps=declared) as slow:
            _,d = plans(text,raw)
            self.assertEqual(slow.call_count,1)
        self.assertEqual(d,declared(text,list(cells(text,raw))))

    def test_abstract_runs(self):
        for n in range(1,9):
            for seq in product(((20,8),(20,13),(29,8),(29,13)),repeat=n):
                runs = []
                m = e = 0
                last = (None,None)
                for k in seq:
                    m += k[1]!=last[1]
                    e += k[0]!=last[0]
                    if k!=last:
                        runs.append([k,0])
                    runs[-1][1] += 1
                    last = k
                s = len(runs)
                h = sum(k[1]==13 for k,length in runs)
                rebate = runs.count([(29,13),1])
                y = 13*n+12*e+12*s+4*h-rebate
                middle = 13*n+12*e+14*s+4*h
                self.assertLessEqual(2*h,s+e)
                self.assertLessEqual(s-e,m-1)
                self.assertLessEqual(9*(middle-y-m+1),y-13*n)

    def test_score_threshold(self):
        self.assertEqual(SHIFT_FLOOR,(LEFT+RIGHT)*5)
        with redirect_stdout(StringIO()) as buf:
            width_grid()
        self.assertIn('789 to 781',buf.getvalue())

    def test_rates(self):
        for x in range(3):
            a,b,*_ = certificate(f'{x}0',x,0)
            self.assertEqual(Fraction(a,b),RATES[x])
        self.assertEqual(step(0,(30,30),(29,29)),((29,32),41,40))
        self.assertEqual(step(0,(29,32),(30,30)),((30,30),40,41))
        self.assertEqual(step(0,(29,32),(29,31)),((29,29),13,13))

    def test_all_versions(self):
        with redirect_stdout(StringIO()):
            rows = load()
        self.assertEqual(sum(v>row[2] for (e,v),row in rows.items()),102)
        self.assertEqual(rows['L',26][:4],(258,10212,18,5750))
        self.assertEqual(rows['H',19][:4],(84,2506,18,2504))
        self.assertEqual(rows['L',40][:4],(523,22507,26,10475))
