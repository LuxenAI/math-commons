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
from native_fast import ROOT, full, extend, padded, previous, witness, width_grid
from native_narrow import step, RATES
from native_pair import (END_BYTES, MIDDLE_FLOOR, MIN_ECI, MIN_SEGMENTS, MIN_SHIFT,
                         SHIFT_FLOOR, WIDE_FLOOR, _interval, cells, plans)
from native_records import MIDDLE, WIDE
from native_run_floor import DECLARATIONS, SEGMENTS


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

    def test_new_exclusions(self):
        # A false closer and an interval with valid endpoints but too
        # few aligned headers to afford a shifted reading.
        for text,raw in [extend(witness(),'','漢汉'*26+'亥'),list(padded())[138]]:
            with patch('native_pair.needs_search',previous):
                with patch('native_exact.declared',wraps=declared) as old:
                    expected = plans(text,raw)
                    self.assertEqual(old.call_count,1)
            with patch('native_exact.declared',side_effect=AssertionError('slow path')):
                self.assertEqual(plans(text,raw),expected)

    def test_fallback(self):
        text,h = (ROOT/'native_limit85.txt').read_text(encoding='utf8').splitlines()
        # A genuine saving, and a flexible boundary with alternate tie orders.
        for t,r in [(text,bytes.fromhex(h)),extend(witness(),'','漢汉'*20+'·、汉亥')]:
            with patch('native_exact.declared',wraps=declared) as slow:
                _,d = plans(t,r)
                self.assertEqual(slow.call_count,1)
            self.assertEqual(d,declared(t,list(cells(t,r))))

    def test_endpoint_alignment(self):
        text,raw = witness()
        self.assertTrue(raw.endswith(END_BYTES))
        # Synthetic off-boundary matches exercise both scan directions.
        spoof = b'x'+raw[:2]+b'y'
        tail = b'x'+END_BYTES+b'y'
        self.assertEqual(_interval(0,len(text)+6,spoof+raw+tail),(2,len(text)))
        self.assertEqual(_interval(0,len(text)+4,raw[:-6]+b'x'*6+tail),(0,0))

    def test_abstract_runs(self):
        for length in range(1,9):
            for inner in product(((20,8),(20,13),(29,8),(29,13)),repeat=length):
                seq = ((15,13),)+inner+((26,8),(26,13))
                n = len(seq)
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
                self.assertLessEqual(9*(middle-y-m+1)+20,y-13*n)
                self.assertLessEqual(27*(middle-y+2*e)+64,5*(y-13*n))

    def test_score_threshold(self):
        self.assertEqual(SHIFT_FLOOR,(LEFT+RIGHT)*5)
        self.assertEqual((MIDDLE_FLOOR,WIDE_FLOOR),(MIDDLE,WIDE))
        self.assertEqual((MIN_ECI,MIN_SEGMENTS),(DECLARATIONS,SEGMENTS))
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
