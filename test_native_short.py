"""Public encoder, repeat pricing, threshold and cross-reader regressions."""
import unittest
from native_exact import shortest
from native_pair import cells, encode
from native_peak import route_peak
from native_short import FIRST, LONG, OUT, rings, sample, samples
from native_period import data, follow
from optimize import band_of, capacity


class ShortShifts(unittest.TestCase):
    def test_images(self):
        for tag,e,v,u,x,y,t,r in samples():
            with self.subTest(case=tag):
                self.assertEqual((OUT/f'{tag}.txt').read_text(encoding='utf8').splitlines(),[t,r.hex()])
                tape = list(cells(t,r))
                k,plan,png = encode(t,r,e,declared=True)
                self.assertEqual((k,plan.bits,route_peak(t,r,plan)),(u,y,3))
                self.assertEqual(png,(OUT/f'{tag}-best.png').read_bytes())
                aligned = [shortest(t,tape,i,aligned=True) for i in range(3)]
                self.assertEqual(aligned[band_of(v)].bits,x)
                self.assertIn('·',t)

    def test_first_cuts(self):
        self.assertEqual([n for e,n,*_ in FIRST],[82,84,83,84])
        self.assertEqual([x-capacity(u,e) for e,n,v,u,x,y in FIRST],[4,36,39,2])
        self.assertEqual([capacity(u,e)-y for e,n,v,u,x,y in FIRST],[18,76,35,0])
        self.assertEqual([capacity(u,e)-y for e,n,v,u,x,y in LONG],[84,110,3,4])
        self.assertEqual(LONG[2][4],1+capacity(37,'Q'))

    def test_loop_prices(self):
        self.assertEqual(len(rings()),12)
        for level,*_ in LONG:
            prices = []
            for copies in (1,2):
                t,r = sample(level,copies,True)
                tape = list(cells(t,r))
                prices.append([shortest(t,tape,i,aligned=a).bits
                               for a in (True,False) for i in range(3)])
            self.assertEqual([y-x for x,y in zip(*prices,strict=True)],
                             [486,516,540,212,216,220])

    def test_periods(self):
        for length in (18,78):
            head,loop,tail = data(length)
            waiting = follow(head)
            self.assertEqual(len(waiting),3)
            self.assertEqual(follow(loop,waiting,True),waiting)
            self.assertEqual(follow(tail,waiting),'')
            self.assertNotIn('·',[c for c,e,m,w in head+loop+tail])


if __name__=='__main__':
    unittest.main()
