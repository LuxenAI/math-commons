"""Cross-check the direct encoder against the existing unrestricted-offset word DP."""
from itertools import combinations_with_replacement
from pathlib import Path
import unittest

import core_encode
from emit import stream
from paired import _search
from parallel_word import spellings


def examples():
    # An independent enumeration of the five repetitions. Pick one raw
    # spelling per text, cycling through the copy tables.
    letters = '÷≤●∵◆↑∥‖′'
    odd = '§∫臧媛娟樽愚大湮按偌模雍贡'
    for i,r in enumerate(combinations_with_replacement(range(9),5)):
        even = ''.join(c*(1+r.count(k)) for k,c in enumerate(letters))
        middle = ''.join(a+b for a,b in zip(even,odd,strict=True))
        text = '”±÷≤●∵◆↑∥‖′∩℃⊥￥＄∠♀△”'+middle+'乱鞐柁釆铎佃ｵ襍璧星邯漯崖豈比亥'
        rows = core_encode.layout(text)
        raw = b''.join(row[(i+j)%len(row)][-1] for j,row in enumerate(rows))
        yield text,raw


class Family(unittest.TestCase):
    def test_all_texts(self):
        n = 0
        for text,raw in examples():
            direct = core_encode.solve(text,raw,1)
            ordinary = _search(text,raw,1,spellings=spellings)
            self.assertEqual(direct.bits,ordinary.bits)
            self.assertEqual(raw,b''.join(w for e,m,w in direct.segments))
            self.assertEqual(sum((e,m,w)==(20,8,b'\x81a') for e,m,w in direct.segments),2)
            if n%53==0:
                for b,v in enumerate((1,10,27)):
                    plan = core_encode.solve(text,raw,b)
                    self.assertEqual(plan.bits,len(stream(v,plan.segments)))
                    self.assertEqual(plan.bits,_search(text,raw,b,spellings=spellings).bits)
            n += 1
        self.assertEqual(n,1287)

    def test_outside(self):
        t,r = next(examples())
        for x,y in ((t[:-1],r),(t+'!',r),(t[:20]+'≤'+t[21:],r),(t[0]*64,r),
                    (t,r[:-1]),(t,r+b'?'),(t,r.replace(b'\x81a',b'\x81b',1))):
            self.assertIsNone(core_encode.solve(x,y,1))
        with self.assertRaises(ValueError):
            core_encode.solve(t,r,3)

    def test_png(self):
        folder = Path('out/core-family')
        text,h = (folder/'input.txt').read_text(encoding='utf8').splitlines()
        raw = bytes.fromhex(h)
        for level,expected in [('M',11),('H',16)]:
            v,plan,png = core_encode.first(text,raw,level)
            self.assertEqual((v,plan.bits),(expected,2016))
            self.assertEqual(png,(folder/f'KK-{level}.png').read_bytes())


if __name__=='__main__':
    unittest.main()
