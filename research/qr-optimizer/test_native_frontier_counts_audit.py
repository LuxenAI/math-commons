"""Match both aggregate sweeps and check the integer elimination at small sizes."""
from collections import Counter
from unittest import TestCase,main

from native_frontier_counts import bounds,joint
from optimize import capacity
from native_frontier_formula import floor,length,bounds as direct
from native_frontier_counts_audit import inverse,possible,proposals


class Inverse(TestCase):
    def test_scores(self):
        total,plain,conditional,earlier = Counter(),Counter(),Counter(),Counter()
        for e,v,u,n,y,known,kind in proposals():
            args = e,v,u,n,y
            score = inverse(*args)
            self.assertEqual(score,joint(*args),args)
            if known:
                self.assertEqual(score,-1,args)
            total[kind] += 1
            plain[kind] += score<0
            conditional[kind] += score<2150
            earlier[kind] += score<2074
        self.assertEqual(total,{'length':102,'price':743})
        self.assertEqual(plain,{'length':6,'price':269})
        self.assertEqual(earlier,{'length':64,'price':652})
        self.assertEqual(conditional,{'length':88,'price':724})

    def test_boundaries(self):
        for threshold in (0,2074,2150):
            for kind,e,v,u,size,low,high,score in bounds(threshold):
                n,y = (low,capacity(u,e)) if kind=='length' else (size,low)
                below = (n-1,y) if kind=='length' else (n,y-1)
                self.assertLess(inverse(e,v,u,*below),threshold,(kind,e,v,u,low))
                if low<high:
                    self.assertGreaterEqual(inverse(e,v,u,n,y),threshold,(kind,e,v,u,low))
                self.assertEqual(low==high,score<threshold)

    def test_direct(self):
        # Test all limits, including budgets away from the frontier.
        for kind,e,v,u,limit,lo,hi in direct():
            if kind!='length':
                continue
            self.assertEqual(min(hi,length(e,v,u,capacity(u,e))),lo)
            previous = float('inf')
            for n in range(67,888):
                p = floor(e,v,u,n)
                self.assertLessEqual(p,previous)
                if p!=float('inf'):
                    self.assertGreater(length(e,v,u,p-1),n)
                    self.assertLessEqual(length(e,v,u,p),n)
                previous = p
        self.assertEqual(length('M',14,13,2672,2074),84)
        self.assertEqual(floor('M',14,13,83,2074),2673)
        self.assertEqual(length('M',14,13,2672),87)
        self.assertEqual(floor('M',14,13,83),2749)
        self.assertEqual(length('M',14,13,0),888)

    def test_elimination(self):
        # A direct s,j,e loop checks every m through a wide budget,
        # including both ends, without using the inverse congruence.
        for n,r,k in ((84,57,1),(85,60,16),(113,89,24),(147,132,8)):
            z = 13*n+32*r-4*k
            for wide in (None,13*n+1250,13*n+1912):
                attainable = set()
                for s in range(32,n+1):
                    for j in range(k,min(k+n-r,s-max(2,k-1))+1):
                        for e in range(max(31,s-2*k),s):
                            m = 13*n+18*s-4*j+12*e
                            w = m+2*s
                            if 27*w-11*z>=42113 and (wide is None or w<=wide):
                                attainable.add(m)
                got = {m for m in range(13*n,43*n+1,2) if possible(n,r,k,z,m,wide)}
                self.assertEqual(got,attainable,(n,r,k,wide))


if __name__=='__main__':
    main()
