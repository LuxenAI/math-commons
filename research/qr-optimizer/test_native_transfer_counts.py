"""Recheck the eliminated variables by direct integral enumeration."""
import unittest

from native_transfer_counts import cases, contenders, bounds


def direct(x,y,one):
    """Scan k directly, recover n, then solve for j from the declaration count."""
    for X in range(x,1+(5*y-7301)//2):
        if one and x!=X:
            continue
        # r<=n and X>=41r. Check both the score and overhead directly.
        for r in range(3,X//41+1):
            if 43*y-18*(X-2*r)<63663 or y+8*X-373*r-30<1355:
                continue
            for k in range(1,(r-1)//2+1):
                n,z = divmod(X-32*r+4*k,13)
                if z or n<r:
                    continue
                for s in range(2*k+1,n+1):
                    lo,hi = k,k+min(n-r,s-2*k-1)
                    # 4j = 13n + 18s + 12e - y.
                    v = 13*n+18*s-y
                    if v%4:
                        continue
                    e = max(31,s-2*k,(4*lo-v+11)//12)
                    j = (v+12*e)//4
                    if j>hi:
                        continue
                    if e>=s or 27*(y+2*s)-11*X<42113:
                        continue
                    yield X,y,n,r,k,s,j,e


class Verify(unittest.TestCase):
    def test_representation(self):
        count = 0
        for key,x,low,p,one in cases():
            for y in range(low,p):
                got = set(contenders(x,y,one))
                self.assertEqual(got,set(direct(x,y,one)),(key,y))
                count += len(got)
                for c in got:
                    X,Y,n,r,k,s,j,e = c
                    self.assertEqual(X,13*n+32*r-4*k)
                    self.assertEqual(Y,13*n+18*s-4*j+12*e)
                    d,a,w,b = c.scores()
                    self.assertEqual(5*b,d+86*(n-r)+12*k)
                    self.assertEqual(8*a+36*(j-k)+108*(s-e),40*d+5*w)
        self.assertEqual(count,80277)

    def test_floors(self):
        rows = list(cases())
        self.assertEqual(len(rows),18)
        gains = {}
        reduced = {}
        conditional = {}
        for key,x,low,p,one in rows:
            plain,cuts = bounds(x,low,p,one)
            other,new = bounds(x,low,p,one,2074)
            if plain>low:
                gains[key] = (plain,p)
            if not one:
                self.assertLess(plain,p)
                if other<p:
                    reduced[key] = (p-other,new[1])
                conditional[key] = cuts[3]
            else:
                self.assertEqual((plain,other,p,cuts[1],new[1]),(10475,10479,10497,64556,64412))
        self.assertEqual(gains,{'39-M':(8205,8206)})
        self.assertEqual(reduced,{'28-L':(1,63698),'31-L':(5,63872),'28-M':(3,63753),'36-M':(8,64002)})
        self.assertEqual(max(conditional.values()),2640)


if __name__=='__main__':
    unittest.main()
