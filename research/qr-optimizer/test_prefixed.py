"""Check the implicit Latin-1 prefix algorithm and its version bound."""
from itertools import product
import unittest
from unittest.mock import patch

from guess import agrees
from mappings import clean, units
from optimize import AN, HEADER, band_of, capacity
import paired
import prefixed


def enumerate_prefixes(data,band):
    """Independent recurrence with every possible last segment."""
    best = [0]
    for j in range(1,len(data)+1):
        total = float('inf')
        for i,cost in enumerate(best):
            part = data[i:j]
            n = j-i
            if part.isdigit():
                total = min(total,cost+HEADER[1][band]+(10*n+2)//3)
            if all(chr(b) in AN for b in part):
                total = min(total,cost+HEADER[2][band]+(11*n+1)//2)
            if agrees(part,-3):
                total = min(total,cost+HEADER[4][band]+8*n)
        best.append(total)
    return {i:v for i,v in enumerate(best) if v<float('inf') and not data[:i].isascii()}


def cap_bound():
    # Widths 9 to 10. Each merged Byte segment is preceded by a
    # declaration or a non-Byte segment. Each predecessor pays once.
    body = {1:4,2:6,4:8,8:13,13:13}
    delta = {m:3*(HEADER[m][1]+b)-4*(HEADER[m][0]+b) for m,b in body.items()}
    assert delta[4]==4
    assert all(delta[m]+delta[4]<=0 for m in body if m!=4)
    assert 3*12-4*12+delta[4]<=0
    assert all(10*(HEADER[m][2]+b)<=11*(HEADER[m][1]+b) for m,b in body.items())
    # Stop at 39 since version 40 has no possible larger source.
    assert all(units(chr(i)).get(3)==bytes([i]) for i in range(256) if clean(chr(i)))
    cases = 0
    for level in 'LMQH':
        for v in range(1,40):
            bound = capacity(v,level)+12
            if band_of(v+1)==band_of(v):
                assert bound<=capacity(v+1,level)
            else:
                assert v in (9,26)
                a,b = (4,3) if v==9 else (11,10)
                assert a*bound//b<=capacity(v+2,level)
            cases += 1
    assert cases==156


class PrefixTests(unittest.TestCase):
    def test_version_bound(self):
        cap_bound()

    def test_prices(self):
        # Includes prefixes failing a guess before a later recovery.
        for size in range(1,6):
            for letters in product('0Aä£q',repeat=size):
                t = ''.join(letters)
                r = t.encode('latin1')
                for band in range(3):
                    expected = enumerate_prefixes(r,band)
                    actual = prefixed.starts(t+'漢',r+b'xx',band)
                    self.assertEqual({i:z[0] for i,z in actual.items()},expected)

    def test_all_declaration_cuts(self):
        # Compare the combined solve with independent solves at every cut.
        for label in ('mañana ','leçon','00990887766ÉAX','££aä','æé0AZ£','ééé',
                      '123ABC','é£'+23*'0','1234ä99999999999999äé'):
            for tail in ('漢','😀','ä','ABC','éF',''):
                t = label+tail
                r = label.encode('latin1')+tail.encode()
                end = next((j for j,c in enumerate(t) if ord(c)!=r[j]),len(t))
                for b in range(3):
                    starts = enumerate_prefixes(r[:end],b)
                    want = []
                    for j,cost in starts.items():
                        if j<len(t):
                            plan = paired._search(t[j:],r[j:],b,{0:(0,None)})
                            if plan:
                                want.append(cost+plan.bits)
                    result = prefixed.extension(t,r,b)
                    self.assertEqual(result.bits if result else None,min(want,default=None))
                    if result:
                        self.assertEqual(b''.join(w for _,_,w in result.segments),r)
                        self.assertLessEqual(paired.declared(t,r,b).bits,result.bits+12)
                        with patch.object(paired,'switches',lambda *args:None):
                            self.assertEqual(prefixed.extension(t,r,b),result)

    def test_legacy_fallback(self):
        with patch.object(prefixed,'extension',side_effect=AssertionError):
            t = 'café'
            r = t.encode('latin1')
            self.assertEqual(prefixed.first(t,r,'L'),paired.first(t,r,'L'))

    def test_failed_guess_and_mismatch(self):
        self.assertIsNone(prefixed.extension('£漢',b'\xa3'+bytes.fromhex('8abf'),0))
        self.assertIsNone(prefixed.extension('é漢',b'\xea'+bytes.fromhex('8abf'),0))


if __name__=='__main__':
    unittest.main()
