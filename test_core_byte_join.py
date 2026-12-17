"""Three independent segment joins and the 79-scalar lookup table."""
from unittest import TestCase

from core_byte_join import EDITS, OUT, join_prices
from core_encode import shortest_layouts, solve
from emit import stream
from extra_words import spellings
from optimize import capacity
from paired import _search


class Joins(TestCase):
    def test_all_layouts(self):
        layouts = shortest_layouts(2)
        self.assertEqual(len(layouts),1860)
        for i,(text,rows) in enumerate(layouts.items()):
            join_prices(rows)
            raw = b''.join(r[(i+j)%len(r)][-1] for j,r in enumerate(rows))
            self.assertEqual(text[31],'魲')
            for b,v in ([(0,9),(1,10),(2,27)] if i%20==0 else [(1,10)]):
                result = solve(text,raw,b)
                self.assertEqual(result.bits,_search(text,raw,b,spellings=spellings).bits)
                self.assertEqual(result.bits,len(stream(v,result.segments)))
                self.assertEqual(raw,b''.join(w for e,m,w in result.segments))
        self.assertIsNone(solve(text,raw[:-1],1))
        self.assertIsNone(solve(text,raw+b'!',1))

    def test_thresholds(self):
        for level,v,spare in [('H',18,0),('H',19,10),('L',11,0),('M',13,0),('Q',16,0)]:
            t,h = (OUT/f'{v}-{level}.txt').read_text(encoding='utf8').splitlines()
            raw = bytes.fromhex(h)
            targets = {t[j] for j in EDITS}
            def kanji(c):
                data,native = spellings(c)
                if c in targets:
                    data = {e:w for e,w in data.items() if e!=20}
                return data,native
            for b,k in enumerate((9,11,13)):
                p = solve(t,raw,b)
                forced = _search(t,raw,b,spellings=kanji)
                self.assertIsNotNone(forced)
                self.assertGreaterEqual(forced.bits,p.bits+3*k)
            self.assertEqual(solve(t,raw,1).bits+spare,capacity(v,level))

    def test_witnesses(self):
        for name,expected in [('middle',(2331,2487,2587)),('wide',(2334,2488,2586))]:
            t,h = (OUT.parent/'core-spine-two'/f'{name}.txt').read_text(encoding='utf8').splitlines()
            self.assertEqual(tuple(solve(t,bytes.fromhex(h),b).bits for b in range(3)),expected)
