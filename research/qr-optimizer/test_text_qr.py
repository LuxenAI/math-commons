"""Regression and short-input enumeration for the text-only solver."""
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from guess import admissible
from optimize import offers, solve
from text_qr import first, payload, plans
from utf8_floor import first_possible


class TextSearch(TestCase):
    def test_raw_enumeration(self):
        # The fixed-byte solver has a different state space. Enumerate
        # every available raw spelling on these short text-only inputs.
        alpha = '0Aé£§αｶ漢馆😀'
        examples = [''.join(pair) for pair in product(alpha,repeat=2)]
        examples += ['££aä','AA1234','éαｶ','漢ｶ館','ｶﾀｶﾅ','£é£','1§02','é€ä']
        for t in examples:
            words = {b''.join(p) for p in product(*(offers(c,True) for c in t))}
            for band in range(3):
                possible = [s.bits for raw in words if (s:=solve(t,raw,band))]
                plan = next(plans(t,band))
                self.assertEqual(plan.bits,min(possible),(t,band))
                self.assertIn(payload(plan),words)
                self.assertEqual(solve(t,payload(plan),band).bits,plan.bits)

    def test_declarations(self):
        for t in ['ｶ'*7,'新宿駅南口集合','สวัสดีครับ','aé¤¹','€Ω12345678','漢字😀']:
            for b in range(3):
                short = next(plans(t,b))
                plan = next(plans(t,b,declared=True))
                self.assertTrue(admissible(3,plan.segments))
                self.assertLessEqual(short.bits,plan.bits)
                with patch('text_qr.switches',lambda *args:None):
                    self.assertEqual(next(plans(t,b,declared=True)).bits,plan.bits)

    def test_gap(self):
        self.assertEqual([first_possible(n,'H') for n in (19,20,21)],[1,2,1])
        self.assertIsNone(first_possible(8858,'L'))
        self.assertEqual(first_possible(8859,'L'),40)
        with patch('text_qr.route',side_effect=AssertionError):
            with self.assertRaises(ValueError):
                first('ｶ'*2952+'aa','L')

    def test_six_classes(self):
        from text_classes import classes, minimum
        for t,z in [('0'*10,48),('A'*10,68),('a'*10,92),
                    ('ｶ'+'a'*9,92),('漢'+'a'*10,108)]:
            self.assertEqual(minimum(classes(t),0)[0],z)
            self.assertEqual(next(plans(t,0)).bits,z)
        # The raw UTF-8 length alone would permit a fit at 40-L.
        with patch('text_qr.route',side_effect=AssertionError):
            with self.assertRaises(ValueError):
                first('a'*2954,'L')

    def test_input(self):
        for text in ('','\n','\ufffd','\ud800'):
            with self.assertRaises(ValueError):
                first(text,'L')
        with self.assertRaises(ValueError):
            first('x','W')

    def test_readers(self):
        t = 'ｶ'*7
        small = first(t,'H')
        explicit = first(t,'H',declared=True)
        self.assertEqual((small.version,explicit.version),(1,2))
        self.assertEqual(small.raw,explicit.raw)
        self.assertEqual(explicit.plan.bits,small.plan.bits+12)
