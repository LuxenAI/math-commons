"""Independent run assignment, capacity and fixed-output regressions."""
from itertools import groupby, product
import unittest

from core_encode import first
from emit import stream
from hanzi import choose, encode, plans, raw_bytes
from hanzi_bound import OUT, SAMPLES
from optimize import band_of, capacity, solve


def all_prices(t):
    allowed = {'汉':(29,), '·':(30,), '、':(29,30)}
    for assignment in product(*(allowed[c] for c in t)):
        row = [0,0,0]
        for page,run in groupby(assignment):
            n = len(list(run))
            for i,header in enumerate([16,18,20]):
                cost = header+13*n
                if page==29:
                    cost = min(cost,[12,20,20][i]+16*n)
                row[i] += 12+cost
        yield row


class Hanzi(unittest.TestCase):
    def test_short(self):
        for n in range(1,8):
            for letters in product('汉·、',repeat=n):
                t = ''.join(letters)
                r,auto,marked = plans(t)
                optimal = list(map(min,zip(*all_prices(t))))
                for b,v in enumerate((1,10,27)):
                    p = marked[b]
                    self.assertEqual((p.bits,len(stream(v,p.segments))),(optimal[b],)*2)
                    self.assertEqual(b''.join(w for e,m,w in p.segments),r)
                    self.assertEqual(auto[b].bits,[16,18,20][b]+13*n)

    def test_first_fit(self):
        for e in 'LMQH':
            for v in range(1,41):
                maximum = (capacity(v,e)-[16,18,20][band_of(v)])//13
                self.assertEqual(choose(plans('汉'*maximum)[1],e)[0],v)
                prices = plans('汉'*(maximum+1))[1]
                if v==40:
                    with self.assertRaises(ValueError):
                        choose(prices,e)
                else:
                    self.assertEqual(choose(prices,e)[0],v+1)

    def test_invalid(self):
        for t in ('','X','汉🙂','汉・字','\n'):
            with self.assertRaises(ValueError):
                raw_bytes(t)
        for c in '—ⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ€':
            self.assertIsNone(plans('汉'+c+'·')[2])
            with self.assertRaises(ValueError):
                encode(c,'H',declared=True)
        with self.assertRaises(ValueError):
            encode('汉','H',raw=b'xx')
        with self.assertRaises(ValueError):
            encode('汉','Z')

    def test_images(self):
        for key,t,e in SAMPLES:
            r,automatic,marked = plans(t)
            self.assertEqual((OUT/(key+'.txt')).read_text(encoding='utf8'),t+'\n'+r.hex()+'\n')
            u,p,png = first(t,r,e)
            self.assertEqual(png,(OUT/(key+'-new.png')).read_bytes())
            self.assertEqual(p,automatic[band_of(u)])
            self.assertEqual(p.bits,solve(t,r,band_of(u)).bits)
            v,d,old = encode(t,e,declared=True,raw=r)
            self.assertEqual(old,(OUT/(key+'-old.png')).read_bytes())
            self.assertEqual(d,marked[band_of(v)])
            self.assertLess(u,v)
            if key=='L-261':
                self.assertEqual((v,u,d.bits-capacity(27,e)),(28,13,1))


if __name__=='__main__':
    unittest.main()
