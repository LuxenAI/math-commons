"""Regression checks for unrestricted lead and the residue-class constructions."""
import unittest
from contextlib import redirect_stdout
from csv import DictReader
from fractions import Fraction
from io import StringIO

from native_carry import LEFT, RIGHT, certificate, grid, loop, prices
from native_carry_audit import DOT, DUAL, flag
from native_cut import OUT as CUT_OUT, RENDER as CUT
from native_pair import encode
from native_queue_bound import paired_floor
from native_residue import OUT, RENDER
from native_run_grid import minimum
from optimize import capacity


class NativeCarry(unittest.TestCase):
    def test_carry(self):
        self.assertEqual(len(DUAL),113)
        for x in DUAL:
            for i in (0,1):
                self.assertEqual(flag(i,x),i)
        self.assertEqual(flag(flag(0,DOT),ord('”')),1)
        self.assertEqual(flag(1,ord('亥')),0)

    def test_loop(self):
        for name,x,y,ratio in [('weights',2,1,Fraction(2,5)),('wide',2,2,Fraction(11,27)),
                               ('middle',1,1,Fraction(18,43))]:
            a,b,V,L,P = certificate(name,x,y)
            self.assertEqual(Fraction(a,b),ratio)
            with redirect_stdout(StringIO()):
                self.assertEqual(loop(x,y),ratio)
            self.assertEqual(set(P),set(range(369)))
            self.assertEqual(L[(15,31),0,0]+V[177][0],b*(41+2*y)-a*(41+2*x))
            join,extend = prices(a,b,x,y)
            self.assertEqual(extend((29,30),(26,31))[0],(26,30))
            self.assertEqual(join((29,29),(29,30)),b*(28+2*y))
            self.assertEqual(join((29,29),(29,31)),b*(28+2*y)-a*(28+2*x))

    def test_grid(self):
        with redirect_stdout(StringIO()) as buf:
            grid()
        self.assertIn('903 789',buf.getvalue())
        self.assertEqual(5*(LEFT+RIGHT),6365)
        x = capacity(39,'L')+1
        self.assertEqual(paired_floor(x,2,5,6365),capacity(25,'L')+65)
        for v,u,e,margin in [(39,25,'M',1),(38,26,'H',13),(39,26,'Q',49)]:
            low = paired_floor(capacity(v-1,e)+1,2,5,6365)
            self.assertEqual(low,capacity(u,e)+margin)
        self.assertEqual(paired_floor(x,2,5,6044),capacity(25,'L'))
        self.assertEqual(minimum(capacity(28,'Q')+1,43,29,13129),capacity(24,'Q')+1)

    def test_wide_bound(self):
        from native_wide import grid, BOUND
        with redirect_stdout(StringIO()):
            excluded,candidates = grid()
        self.assertEqual(BOUND,35316)
        self.assertEqual(len(candidates),4)
        for e,v,u,gap in excluded:
            x = capacity(v-1,e)+1
            y = capacity(u,e)
            self.assertLess(27*y-11*x,BOUND)
            limit = paired_floor(x,11,27,BOUND)
            self.assertEqual(limit,y+gap)
            self.assertTrue(any(27*limit-11*t>=BOUND and (limit-t)%2==0
                                for t in (x,x+1)))
        for e,v,u in (('Q',38,26),('H',39,28)):
            path = OUT.parent/'native-short'/f'{e}-loop'
            text,raw = path.with_suffix('.txt').read_text(encoding='utf8').splitlines()
            best,plan,png = encode(text,bytes.fromhex(raw),e,declared=True)
            self.assertEqual(best,u)
            self.assertEqual(png,path.with_name(path.name+'-best.png').read_bytes())
            self.assertEqual(v-u,12 if e=='Q' else 11)

    def test_prices(self):
        with (OUT/'prices.csv').open() as inp:
            rows = list(DictReader(inp))
        self.assertEqual(len(rows),53)
        cases = {}
        for row in rows:
            e = row['level']
            v,u,x,y = (int(row[k]) for k in ('aligned','best','X','Y'))
            exact = bool(int(row['one_bit_required']))
            self.assertTrue(capacity(v-1,e)<x<=capacity(v,e))
            self.assertTrue(capacity(u-1,e)<y<=capacity(u,e))
            self.assertEqual((x-y)%2,0)
            self.assertGreaterEqual(5*y-2*x,6365)
            if exact:
                self.assertEqual(x,capacity(v-1,e)+1)
            cases[v,e,exact] = u,x,y
        self.assertEqual(len(cases),53)
        self.assertEqual({k:cases[k] for k in RENDER},RENDER)

    def test_larger_search(self):
        def costs(folder):
            with (folder/'prices.csv').open() as inp:
                return {(r['level'],int(r['aligned']),int(r['one_bit_required'])):int(r['Y'])
                        for r in DictReader(inp)}
        restricted,broader = costs(OUT),costs(CUT_OUT)
        self.assertEqual(restricted.keys(),broader.keys())
        gains = [restricted[k]-y for k,y in broader.items()]
        self.assertEqual((min(gains),max(gains),gains.count(0)),(0,11,41))
        self.assertEqual(broader['L',40,0],10475)
        self.assertEqual(broader['L',40,1],10497)

    def test_images(self):
        for folder,examples in ((OUT,RENDER),(CUT_OUT,CUT)):
            self.check_images(folder,examples)

    def check_images(self,folder,examples):
        for (v,e,exact),(u,x,y) in examples.items():
            tag = f'{e}-{v}'+('-one' if exact else '')
            t,h = (folder/f'{tag}.txt').read_text(encoding='utf8').splitlines()
            k,p,png = encode(t,bytes.fromhex(h),e,declared=True)
            self.assertEqual((k,p.bits),(u,y))
            self.assertEqual(png,(folder/f'{tag}-best.png').read_bytes())


if __name__=='__main__':
    unittest.main()
