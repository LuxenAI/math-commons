"""Check transfer arithmetic on exhaustively split short mode strings and real plans."""
from csv import DictReader
from functools import cache
from itertools import groupby, product
from unittest import TestCase, main

from native_transfer import PRICES, grid, middle, wide
from native_transfer_runs import edge
from optimize import capacity


def price(segments, band):
    # (mode, assignment, length) with 1 denoting Kanji and 0 denoting Hanzi.
    cost, prev = 0, None
    for kanji, assignment, run in segments:
        cost += 13*run + (14 if kanji else 18) + 2*band
        if prev != assignment:
            cost += 12
        prev = assignment
    return cost


def compose(modes, changes):
    result = []
    assignment = 0
    for mode, change in zip(modes, (True,)+changes):
        assignment += change
        if result and not change and result[-1][0] == mode:
            result[-1][2] += 1
        else:
            result.append([mode,assignment,1])
    return result


def plans(n):
    for modes in product((0,1), repeat=n):
        aligned, shifted = [], []
        for changes in product((False,True), repeat=n-1):
            run = compose(modes,changes)
            if any(changes):
                shifted.append(run)
            if all(a == b == 0 or change == (a != b)
                   for a,b,change in zip(modes,modes[1:],changes)):
                aligned.append(run)
        yield from product(aligned,shifted)


@cache
def bounds(x,y,w,one):
    return middle(x,y,one)+(wide(x,w),)


class TestTransfer(TestCase):
    def check(self, aligned, shifted):
        x, xm = price(aligned,1), price(aligned,0)
        y, w = price(shifted,0), price(shifted,1)
        r, s = len(aligned), len(shifted)
        k = sum(c[0] for c in aligned)
        j = sum(c[0] for c in shifted)
        h = sum(a[1]==b[1] for a,b in zip(shifted,shifted[1:]))
        d, a, e = 5*y-2*x, 43*y-18*xm, 27*w-11*x
        self.assertEqual(8*a+36*(j-k+3*h),40*d+5*e)
        self.assertEqual((w-x)%4,0)
        self.assertEqual(x-xm,2*r)
        self.assertEqual(w-y,2*s)
        for dx,dy,one in ((0,0,True),(0,1,True),(0,0,False),(1,1,False),(2,0,False),(5,2,False)):
            du, au, eu = bounds(x-dx,y+dy,w+dy,one)
            self.assertLessEqual(d,du)
            self.assertLessEqual(a,au)
            self.assertLessEqual(e,eu)
        return x,y,w,d,a,e

    def test_tiny(self):
        count = 0
        for n in range(2,8):
            for pair in plans(n):
                self.check(*pair)
                count += 1
        self.assertEqual(count,47270)

    def test_witnesses(self):
        def parse(path):
            return [(int(m)==8,int(page),len(raw)//4)
                    for page,m,raw in map(str.split,path.read_text().splitlines())]
        base = PRICES.parent
        for key in ('L-40','H-33','H-37','M-38','Q-33'):
            pair = (parse(base/f'{key}-{p}.segments') for p in ('aligned','best'))
            scores = self.check(*pair)
            if key=='L-40':
                self.assertEqual(scores,(22507,10475,10727,7361,63047,42052))

    def test_overhead(self):
        # Compare both directions with a direct assignment minimization.
        def runs(w):
            return sum(1 for _ in groupby(w))
        for length in range(1,6):
            for labels in product((20,29,30,31),repeat=length):
                r = min(runs(w) for w in product(*((29,30) if k==31 else (k,) for k in labels)))
                for changes in product((0,1),repeat=length-1):
                    pages = [0]
                    for inc in changes:
                        pages.append(pages[-1]+inc)
                    cells = list(zip(pages,labels))
                    expected = 117*(length-r)+12*sum(changes)
                    expected += sum((14 if c==20 else 18)*inc
                                    for inc,c,d in zip(changes,labels,labels[1:])
                                    if (c==20)==(d==20))
                    for order in (cells,reversed(cells)):
                        state, total = None,0
                        for cell in order:
                            state,cost = edge(state,cell)
                            total += cost
                        self.assertEqual(total,expected)

    def test_boundaries(self):
        # Independent exhaustive check of the 1,355 envelope at all 53 starts.
        # Try every possible X at the aligned version and derive the best
        # competing price of the same residue for that fixed X.
        with PRICES.open(encoding='ascii') as inp:
            rows = list(DictReader(inp))
        for ver in (False,True):
            result = grid(rows,ver,1355)
            for row in rows:
                v, u = int(row['aligned']),int(row['best'])
                e, one = row['level'],int(row['one_bit_required'])
                x = capacity(v-1,e)+1
                last = x if one else capacity(v,e)
                ceiling = capacity(u-1,e) if ver else int(row['Y'])-1
                mid = min(ceiling,capacity(26,e))
                cols = [[],[],[]]
                for cost in range(x,last+1):
                    y = mid-(mid-cost)%2
                    r = (8*cost+y-1373)//373
                    cols[0].append(5*y-2*cost)
                    cols[1].append(43*y-18*(cost-2*r))
                    if ceiling>capacity(26,e):
                        w = ceiling-(ceiling-cost)%4
                        cols[2].append(27*w-11*cost)
                actual = result[v,e,one]
                for candidates,upper in zip(cols,actual):
                    if candidates:
                        self.assertEqual(max(candidates),upper)
                    else:
                        self.assertLess(upper,0)

    def test_budget(self):
        with PRICES.open(encoding='ascii') as inp:
            rows = list(DictReader(inp))
        for overhead,ver,regular,special in [
                (0,False,(7451,64325,42112),(7481,64663)),
                (0,True,(7300,62999,39156),(6041,52243)),
                (1355,False,(7451,64217,42112),(7481,64555)),
                (1355,True,(7300,62916,39156),(6041,52171))]:
            table = grid(rows,ver,overhead)
            self.assertEqual(len(table),53)
            cols = zip(*(p for k,p in table.items() if not k[2]))
            self.assertEqual(tuple(map(max,cols)),regular)
            self.assertEqual(table[40,'L',1][:2],special)
            if not ver:
                mid = [a for k,(d,a,f) in table.items() if not k[2] and f<0]
                self.assertEqual(len(mid),45)
                self.assertEqual([sum(a<c for a in mid) for c in (63663,64000)],
                                 [28,43] if overhead else [24,41])


if __name__=='__main__':
    main()
