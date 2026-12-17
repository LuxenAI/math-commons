"""Cross-check both repeat caps, the two-price witness and the equality census."""
from csv import DictReader
from hashlib import sha256
from math import comb
from unittest import TestCase,main
from zipfile import ZipFile

from emit import stream
from native_strict_deeper import ARCHIVE,DATA,TWO,DIGEST,LOW,GRID,parse,grid
from native_strict_ten import profiles,OUT
from test_native_strict_ten import exterior
from optimize import capacity


class Deeper(TestCase):
    def test_prices(self):
        self.assertEqual(sha256(DATA.read_bytes()).hexdigest(),DIGEST)
        self.assertEqual(sha256(TWO.read_bytes()).hexdigest(),LOW)
        prices = parse(DATA.read_bytes())
        result = {}
        # Count exterior runs directly, using both endpoint parities.
        for (n,d),(m,w) in prices.items():
            for extra in range(770-n):
                for k,t,a,b in exterior(extra,12-d):
                    j = n+extra,d+k,t
                    x,y = result.get(j,(10**8,10**8))
                    result[j] = min(m+a,x),min(w+b,y)
        items = list(profiles(prices,769,12))
        self.assertEqual({(n,d,t):(m,w) for n,d,t,m,w in items},result)
        self.assertEqual(min(m-32*n+37*d for n,d,t,m,w in items if m<=capacity(26,'L')),893)
        self.assertEqual(min(w-34*n+39*d for n,d,t,m,w in items if w<=capacity(40,'L')),899)
        with GRID.open(encoding='ascii') as f:
            table = list(DictReader(f))
        actual = [tuple(map(str,row)) for d in range(10,13) for row in grid(items,d)]
        self.assertEqual([tuple(row.values()) for row in table],actual)
        self.assertEqual(len(actual),267)

    def test_prices_on_same_bytes(self):
        with ZipFile(ARCHIVE) as z:
            self.assertEqual(len(z.namelist()),25)
            key,other = 'M-29-11','Q-34-11'
            self.assertEqual(z.read(key+'.txt'),z.read(other+'.txt'))
            text,h = z.read(key+'.txt').decode().splitlines()
            self.assertEqual(len(text),230)
            for k,e,v,u,y in [(key,'M',29,25,7846),(other,'Q',34,32,8290)]:
                for label,version,bits in [('aligned',v,9562),('best',u,y)]:
                    data = z.read(k+'-'+label+'.segments').decode().splitlines()
                    segs = [(int(a),int(m),bytes.fromhex(w)) for a,m,w in map(str.split,data)]
                    self.assertEqual(b''.join(t for a,m,t in segs).hex(),h)
                    self.assertEqual(len(stream(version,segs)),bits)
                    self.assertLess(capacity(version-1,e),bits)
                    self.assertGreaterEqual(capacity(version,e),bits)

    def test_equality(self):
        with (OUT/'native-strict-sum.csv').open(encoding='ascii') as f:
            table = list(DictReader(f))
        count = 0
        for n,row in enumerate(table,67):
            self.assertEqual((int(row['cells']),int(row['repeats'])),(n,101-n))
            c = sum(v*comb(16,n-i-j-67)*comb(3,j)*2**j
                    for i,v in [(0,19),(2,93),(4,110),(6,31)] for j in range(4)
                    if n-i-j>=67)
            self.assertEqual(c,int(row['texts']))
            count += c
        self.assertEqual((len(table),count),(26,447676416))
        with ZipFile(OUT/'native-strict-sum.zip') as z:
            entries = [z.read(p).decode().splitlines() for p in z.namelist() if p.endswith('.txt')]
            self.assertEqual(len(z.namelist()),145)
            self.assertEqual(len({t for t,h in entries}),29)
            self.assertEqual(len({h for t,h in entries}),29)
            self.assertTrue(all(len(t)==87 and '·' not in t and len(h)==348 for t,h in entries))


if __name__=='__main__':
    main()
