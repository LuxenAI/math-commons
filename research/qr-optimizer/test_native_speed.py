"""Exact segment, tie, infeasible-input and pending-prefix checks."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from unittest import TestCase

from core_native_align import native
from mappings import PLAIN,reversible
from native_exact import _choices,declared
from native_exact_check import sample
from native_pair import cells
from native_speed import check,reference


class JointBands(TestCase):
    def same(self,text,raw):
        tape = list(cells(text,raw))
        got = declared(text,tape)
        self.assertEqual(got,reference(text,tape))
        return got

    def test_shared_cells(self):
        with redirect_stdout(StringIO()):
            words,_ = native()
        missing = 0
        for c,w in sorted(words):
            missing += self.same(c,w) is None
        self.assertEqual((len(words),missing),(13989,12))
        self.assertLessEqual(_choices.cache_info().currsize,8192)

    def test_ties(self):
        # The punctuation can use page 29 or 30. At middle and wide
        # widths the page costs tie. At narrow width Byte on 29 wins.
        plans = self.same('、',PLAIN['、'])
        self.assertEqual([p.segments[0][:2] for p in plans],[(29,4),(29,13),(29,13)])
        for letters in product('漢汉、·€',repeat=4):
            text = ''.join(letters)
            raw = b''.join(PLAIN[c] if c in PLAIN else reversible(c) for c in text)
            self.same(text,raw)

    def test_unfinished(self):
        text,raw,_ = sample('mark')
        # Test truncation at every cell, including incomplete UTF-8
        # emissions, live reader leads and the first full return.
        feasible = [self.same(text[:i],raw[:2*i]) is not None for i in range(1,len(text)+1)]
        self.assertTrue(feasible[-1])
        self.assertIn(False,feasible)

    def test_whole_archive(self):
        with redirect_stdout(StringIO()):
            groups = check()
        self.assertEqual(sum(map(len,groups.values())),338)
