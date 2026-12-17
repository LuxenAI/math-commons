"""Cross-check the strict ten-repeat search against ordinary exterior runs."""
from csv import DictReader
from functools import cache
from itertools import groupby,product
from unittest import TestCase,main
from zipfile import ZipFile

from emit import stream
from native_strict_ten import aligned,compare,profiles,BOUNDS,PRICES,OUT
from optimize import capacity


@cache
def exterior(n,limit):
    """Enumerate unmerged run counts and endpoints, without appending cells."""
    if n==0:
        return {(0,1,0,0)}
    result = set()
    for repeated in range(min(n-1,limit)+1):
        r = n-repeated
        # For positive runs on both sides only their parities matter.
        for left in range(min(2,r-1)+1):
            choices = []
            for count in (left,r-left):
                # Adjacent Hanzi, far Kanji, difference of H and K runs.
                if not count:
                    choices.append([(0,0,0)])
                else:
                    choices.append([(h,int(h!=count%2),(count%2)*(2*h-1)) for h in (0,1)])
            for (h,k,t),(H,K,T) in product(*choices):
                d = repeated+h+H
                if d<=limit:
                    result.add((d,1-k-K,41*n-28*repeated+2*(t+T),43*n-30*repeated+2*(t+T)))
    return result


class Ten(TestCase):
    def test_ends(self):
        # Use a single Hanzi as a stand-in for the two fixed boundary modes.
        for n in range(7):
            raw = set()
            for left in range(n+1):
                for word in product('HK',repeat=n):
                    a,b = word[:left],word[left:]
                    runs = [k for k,_ in groupby(a+('H',)+b)]
                    d = n+1-len(runs)
                    if d>2:
                        continue
                    ext = [k for side in (a,b) for k,_ in groupby(side)]
                    m = 13*n+sum(30 if k=='H' else 26 for k in ext)
                    t = runs.count('H')-runs.count('K')
                    raw.add((d,t,m,m+2*len(ext)))
            self.assertEqual(raw,exterior(n,2))
        self.assertIn((0,0,39,41),exterior(1,0))
        self.assertNotIn((0,1,39,41),exterior(1,0))

    def test_profiles(self):
        prices = {}
        for line in PRICES.read_text().splitlines():
            n,d,m,w = map(int,line.split())
            prices[n,d] = m,w
        brute = {}
        for (n,d),(m,w) in prices.items():
            for extra in range(537-n):
                for k,t,a,b in exterior(extra,10-d):
                    key = n+extra,d+k,t
                    x,y = brute.get(key,(10**8,10**8))
                    brute[key] = min(x,m+a),min(y,w+b)
        entries = list(profiles(prices,536))
        self.assertEqual({(n,d,t):(m,w) for n,d,t,m,w in entries},brute)
        with BOUNDS.open(encoding='ascii') as f:
            rows = list(DictReader(f))
        for r,(e,v,u,n,lo,b,joint,miss) in zip(rows,compare(entries),strict=True):
            self.assertEqual((r['level'],int(r['aligned_version'])),(e,v))
            self.assertEqual(int(r['length_floor_lead_three']),lo)
            self.assertEqual(int(r['joint_at_lead_three']),int(joint))
            self.assertEqual(r['shorter_miss_through_ten_repeats'],'' if miss is None else str(miss))

    def test_area(self):
        with ZipFile(OUT/'native-strict-length.zip') as z:
            for e,n,y in [('L',292,9880),('M',229,7851)]:
                def read(label):
                    src = z.read(e+'-29-'+label+'.segments').decode().splitlines()
                    return [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,src)]
                a,b = read('aligned'),read('best')
                self.assertEqual(len(a),n-10)
                self.assertEqual(b''.join(w for _,_,w in a),b''.join(w for _,_,w in b))
                x = len(stream(29,a))
                self.assertEqual(x,aligned(n,10,1-(a[0][1]==8)-(a[-1][1]==8),29))
                self.assertEqual(len(stream(25,b)),y)
                self.assertTrue(capacity(28,e)<x<=capacity(29,e))
                self.assertTrue(capacity(24,e)<y<=capacity(25,e))


if __name__=='__main__':
    main()
