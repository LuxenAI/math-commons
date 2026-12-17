"""Check the forward bit floors independently by solving for X from a Y budget."""
from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase

from native_atlas import PAGE,proof_line,records
from native_bias import split
from native_bands import thresholds
from native_records import EXACT,SHIFT_OVERHEAD,band_floor,COVER,WIDE_COVER,MINIMUM,OVERHEAD,SEGMENTS,analyze,capacity,load,price


def maximum_aligned(y,wide,start):
    upper = -1
    # The largest y of each residue class dominates its smaller prices.
    step = 4 if wide and start>=28 else 2
    for candidate in range(y,y-step,-1):
        m = candidate-(2*SEGMENTS if wide else 0)
        cells = (m-OVERHEAD)//13
        cells -= (cells-candidate)%step
        if cells<MINIMUM:
            continue
        x = min(45*cells,(5*m-COVER)//2)
        if wide:
            x = min(x,(27*candidate-WIDE_COVER)//11)
        x -= (x-cells)%step
        if start<=27:
            # Increase X by two. The required run count can rise by at most one.
            x -= 2*max(1,(x-13*cells+31)//32)
        upper = max(upper,x)
    return upper


def middle_budget(x,y,v):
    if v<=27:
        return 43*y-18*x
    # Sweep every possible X. At fixed X use the largest Y of equal
    # parity. Both the r upper bound and score increase with Y.
    def upper(base):
        return max(43*b-18*u+36*((b+8*u-base-SHIFT_OVERHEAD)//373)
                   for u in range(x,capacity(40,'L')+1) for b in [y-(y-u)%2])
    top = upper(18)
    return upper(30) if top<EXACT+975 else top


class TestRecords(TestCase):
    def test_band_floor(self):
        for e in 'LMQH':
            for v in range(10,41):
                x = capacity(v-1,e)+1
                first = price(v,e,False)
                b = band_floor(v,e,first)
                if b>first:
                    self.assertLess(middle_budget(x,b-1,v),EXACT,(e,v))
                if b<=capacity(26,e):
                    self.assertGreaterEqual(middle_budget(x,b,v),EXACT,(e,v))


    def test_isolation(self):
        self.assertEqual(band_floor(39,'M',price(39,'M',False)),8205)
        self.assertEqual(8204+8*16818-373*379-30,1351)
        self.assertLess(1351,SHIFT_OVERHEAD)

    def test_all_price_residues(self):
        for wide,scale,unit in [(False,4440,5),(True,4671,27)]:
            for r in range(unit):
                score = unit*1217-r
                right,b,trim,bound = split(score,500,wide,True)
                self.assertEqual((right,b,trim,bound),(717,scale,r*(scale//unit),score))
        with redirect_stdout(StringIO()):
            for r in range(43):
                right,flags = thresholds(43*1217-r,500,255)
                self.assertEqual(right,717)
                self.assertEqual([f for f in flags if 'TRIM_RIGHT' in f],
                                 [f'-DTRIM_RIGHT={148*r}'] if r else [])

    def test_inverse(self):
        for e in 'LMQH':
            for v in range(10,41):
                for wide in (False,True):
                    p = price(v,e,wide)
                    self.assertLessEqual(maximum_aligned(p-1,wide,v),capacity(v-1,e))
                    self.assertGreater(maximum_aligned(p,wide,v),capacity(v-1,e))

    def test_all_destinations(self):
        with redirect_stdout(StringIO()):
            rows = load()
            answers = analyze(rows)
        self.assertEqual(len(answers),160)
        total = left = 0
        for e,v,a,u,low,y in answers:
            self.assertEqual((u,y),rows[e,v][2:4])
            for d in range(1,v):
                total += 1
                possible = d>=u or (d>=10 and maximum_aligned(capacity(d,e),d>=27,v)>capacity(v-1,e))
                if possible and d<u and d<=26:
                    possible = middle_budget(capacity(v-1,e)+1,capacity(d,e),v)>=EXACT
                self.assertEqual(possible,d>=a,(e,v,d))
                left += possible
            self.assertEqual(a,u)
            if v<=27 or u>=27:
                self.assertEqual(low,y)
        self.assertEqual((total,left),(3120,717))

    def test_selector_proof_lines(self):
        with redirect_stdout(StringIO()):
            rows = load()
            bounds = analyze(rows)
        limits = records(rows)
        page = PAGE.read_text(encoding='utf8')
        self.assertEqual(len(limits),160)
        self.assertNotIn('orange underline',page)
        self.assertIn('violet underline',page)
        self.assertEqual(page.count('<div class="proof grid">'),17)
        self.assertEqual(page.count('<div class="proof bits">'),143)
        for e,v,a,u,low,y in bounds:
            self.assertEqual(limits[e,v],(a,low))
            state,line = proof_line(a,u,low,y,e)
            self.assertEqual(state,'open' if a<u else 'bits' if low==y else 'grid')
            self.assertIn(f'title="{line}"><input type="radio" name="pick" id="{e}-{v}"',page)
            self.assertIn(f'<strong>No lead limit</strong> {line}</div>',page)

    def test_critical_exclusions(self):
        for e,v,d,miss in [('L',40,25,251),('M',40,26,57),('Q',37,25,50),
                           ('H',37,26,66),('H',38,27,109),('L',29,19,1)]:
            self.assertEqual(price(v,e,d>=27),capacity(d,e)+miss)
