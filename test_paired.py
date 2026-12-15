"""Tests for the opt-in paired decoder path and independent bounds."""
import unittest
from unittest.mock import patch

import emit
from cases import cycle, hotel
from joint_floor import bounds
from optimize import solve
from orbit import example, old, price
from paired import declared, first


class PairedTests(unittest.TestCase):
    def test_boundary(self):
        for n in (0,1,7,8,9,17):
            text,raw = example(n)
            expected = bounds(n)
            self.assertEqual(expected,price(n))
            for band,v in enumerate((1,10,27)):
                plan = declared(text,raw,band)
                self.assertEqual(plan.bits,expected[band])
                self.assertEqual(len(emit.stream(v,plan.segments)),plan.bits)
                self.assertEqual(b''.join(x for _,_,x in plan.segments),raw)
                self.assertEqual(solve(text,raw,band).bits,old(n)[band])

    def test_neutral_prefix(self):
        for prefix in ('1234567890123456789','QR CODE 12345'):
            text,raw = prefix+'€',prefix.encode()+b'\x80'
            candidate = declared(text,raw,0)
            self.assertEqual(candidate.bits,solve(text,raw,0).bits)
            self.assertEqual(candidate.segments[0][1],1 if prefix.isdecimal() else 2)
            first(text,raw,'Q')

    def test_original_paths(self):
        for text,raw in [hotel(),cycle(32),('ABC',b'ABC'),('😀','😀'.encode())]:
            _,plan,_ = first(text,raw,'L')
            self.assertLessEqual(plan.bits,solve(text,raw,0).bits)

    def test_no_match(self):
        self.assertIsNone(declared('A',b'B',0))
        with self.assertRaises(ValueError):
            first('A',b'B','L')

    def test_actual_reader_controls(self):
        text,raw = example(17)
        old_render = emit.render
        calls = []
        def reject_candidate(*args):
            calls.append(args[3])
            if len(calls)==1:
                raise ValueError('Deliberate reader rejection')
            return old_render(*args)
        with patch.object(emit,'render',reject_candidate):
            v,plan,_ = first(text,raw,'L')
        self.assertEqual(calls,[16,17])
        self.assertEqual((v,plan.bits),(17,5026))


if __name__=='__main__':
    unittest.main()
