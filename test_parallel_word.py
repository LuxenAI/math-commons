"""Regression checks for the experimental one-word extension."""
from unittest import TestCase
from unittest.mock import patch

import paired
import parallel_word
import prefixed
from parallel_example import example


class ParallelWord(TestCase):
    def test_only_one_word(self):
        self.assertEqual(parallel_word.spellings('‖'),paired.js_options('‖'))
        byte,native = paired.js_options('∥')
        self.assertNotIn((8,b'\x81a'),native)
        self.assertEqual(parallel_word.spellings('∥'),(byte,native+((8,b'\x81a'),)))
        self.assertEqual(paired.js_options('∥'),(byte,native))

    def test_pure_alias_rejected(self):
        # The two readers disagree on an isolated pair.
        self.assertEqual(list(parallel_word.extra('∥',b'\x81a',0)),[None])
        with self.assertRaises(ValueError):
            parallel_word.first('∥',b'\x81a','L')

    def test_unrelated_input(self):
        for t in ('123456789', 'café', '∥'):
            with self.subTest(t=t):
                args = (t,t.encode(),'Q')
                self.assertEqual(prefixed.first(*args),parallel_word.first(*args))

    def test_no_old_cuts(self):
        t,raw = example()
        with patch('paired.can_improve',return_value=False),patch('prefixed.divergent_possible',return_value=False):
            v,p,_ = parallel_word.first(t,raw,'L')
        self.assertEqual((v,p.bits),(32,15258))

    def test_switch_pruning(self):
        t,raw = example('base')
        with patch('paired.switches',return_value=None):
            self.assertEqual(next(parallel_word.extra(t,raw,2)).bits,14738)
