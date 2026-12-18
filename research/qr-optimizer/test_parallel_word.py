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


class WholeBlockBounds(TestCase):
    def test_price_window(self):
        from parallel_nine import TARGETS as nine,example
        from parallel_ten import TARGETS as ten
        from optimize import capacity

        for v,stem,table in [(31,'nine',nine),(30,'ten',ten)]:
            cap = capacity(v,'L')
            slack = set()
            for tag,(count,n,old,byte,kanji) in table.items():
                t,r = example(tag,f'parallel_{stem}.json')
                self.assertEqual((len(t),len(r)),(count,n))
                self.assertEqual((t.count('∥'),r.count(b'\x81a')),(1,1))
                self.assertGreater(old,capacity(39,'L'))
                self.assertEqual(byte-kanji,7)
                if tag=='first':
                    self.assertLessEqual(byte,cap)
                else:
                    self.assertEqual(old,capacity(39,'L')+1)
                    self.assertGreater(byte,cap)
                    slack.add(cap-kanji)
            self.assertEqual(slack,set(range(7)))

    def test_block_assumptions(self):
        from parallel_full import live_scalar_graph
        for t,r in [('A',b'A'),('ط�',b'\xd8\xb7?'),('ط',b'\xd8\xb7\xfe\xff')]:
            with self.assertRaises(AssertionError):
                live_scalar_graph(t,r)

    def test_native_range(self):
        from parallel_full import cpp_native
        for mode,valid,bad in [(8,'8161','817f'),(13,'a1fc','abfc')]:
            self.assertTrue(cpp_native(mode,bytes.fromhex(valid)))
            self.assertFalse(cpp_native(mode,bytes.fromhex(bad)))


class CountCertificate(TestCase):
    def test_charge_cancels_at_equal_counts(self):
        from parallel_counts import minimum,follow
        vertices = (0,0),(1,1),(2,2)
        a,b,c = vertices
        edges = [(a,b,12,{'u':1,'v':-1}), (b,c,15,{'v':1,'u':-1}),
                 (a,c,20,{'u':1,'v':-1})]
        self.assertEqual(minimum(edges,c,{}),20)
        self.assertEqual(minimum(edges,c,{'u':12}),27)
        total,diff = follow(edges,c,[0,1])
        self.assertEqual(total,27)
        self.assertFalse(any(diff.values()))
        with self.assertRaises(AssertionError):
            follow(edges,c,[1])
        with self.assertRaises(AssertionError):
            follow(edges,c,[0])

    def test_eleven_version_cases(self):
        from parallel_nine import example
        from parallel_eleven import TARGETS
        from optimize import capacity

        self.assertEqual(capacity(29,'L'),13048)
        for tag,(n,size,old,byte,kanji) in TARGETS.items():
            with self.subTest(tag=tag):
                t,r = example(tag,'parallel_eleven.json')
                self.assertEqual((len(t),len(r)),(n,size))
                self.assertLess(capacity(39,'L'),old)
                self.assertLessEqual(old,capacity(40,'L'))
                self.assertLess(capacity(28,'L'),kanji)
                self.assertLessEqual(kanji,capacity(29,'L'))
                self.assertEqual(byte-kanji,7)
        self.assertEqual(TARGETS['six'][3],capacity(29,'L')+1)
        self.assertEqual(TARGETS['light'][4],capacity(29,'L')-30)

    def test_exact_transition_window(self):
        from optimize import capacity
        from parallel_nine import example
        from parallel_limit import TARGETS
        top = capacity(29,'L')
        threshold = capacity(39,'L')+1
        self.assertEqual(threshold-top,9449)
        keys = ['fill',*[f'window{i}' for i in range(1,7)],'boundary']
        for spare,tag in enumerate(keys):
            n,size,old,byte,kanji = TARGETS[tag]
            with self.subTest(tag=tag):
                t,r = example(tag,'parallel_limit.json')
                self.assertEqual((len(t),len(r)),(n,size))
                self.assertEqual((old,kanji),(threshold,top-spare))
                self.assertEqual(byte-kanji,7)
                self.assertEqual(byte>top,spare<7)
        t,r = example('earlier','parallel_limit.json')
        self.assertEqual(example('digits','parallel_limit.json'),(t+'314159',r+b'314159'))
        self.assertEqual(TARGETS['short'][4]-capacity(28,'L'),557)
