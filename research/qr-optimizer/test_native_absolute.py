"""Independent checks of the three price floors and their attaining paths."""
from itertools import groupby,product
from unittest import TestCase

from emit import render,stream
from native_absolute import MINIMA,OUT,candidate,relaxed
from native_limit import charge
from native_peak import route_peak
from optimize import Plan,capacity


def segments(name):
    result = []
    for row in (OUT/name).read_text(encoding='ascii').splitlines():
        e,m,raw = row.split()
        result.append((int(e),int(m),bytes.fromhex(raw)))
    return tuple(result)


class AbsolutePrice(TestCase):
    def test_relaxation_and_merge(self):
        kinds = ((15,13),(20,8),(25,8),(25,13),(29,8),(29,13),(30,13))
        for n in range(1,5):
            for seq in product(kinds,repeat=n):
                chunks = [(e,m,len(list(g))) for (e,m),g in groupby(seq)]
                total = 13*n+sum(12 if i==0 or e!=chunks[i-1][0] else 0
                                 for i,(e,m,k) in enumerate(chunks))
                total += sum(12 if m==8 else 15 if e==29 else 16 for e,m,k in chunks)
                self.assertEqual(total,sum(relaxed(p,*q) for p,q in zip(((0,0),)+seq,seq)))
                for b in range(3):
                    last,price = (0,0,0),13*n
                    for e,m in seq:
                        inc,last = charge(b,last,e,m)
                        price += inc
                    extra = sum(1 for e,m,k in chunks if e==29 and m==13 and (b or k>=2))
                    self.assertEqual(price,total+2*b*len(chunks)+extra)

    def test_all_widths(self):
        self.assertEqual(len(candidate()),114)
        for n,prices in [(67,(2103,2201,2299)),(68,(2104,2200,2296))]:
            text,h = (OUT/f'{n}.txt').read_text(encoding='utf8').splitlines()
            raw = bytes.fromhex(h)
            self.assertEqual((len(text),len(raw)),(n,2*n))
            for b,v in enumerate((9,10,27)):
                parts = segments(f'{n}-width-{b}.segments')
                self.assertEqual(len(parts),49 if n==67 else 48)
                self.assertEqual(len(list(groupby(parts,key=lambda x:x[0]))),43)
                self.assertEqual(b''.join(w for e,m,w in parts),raw)
                self.assertEqual(len(stream(v,parts)),prices[b])
                self.assertEqual(route_peak(text,raw,Plan(prices[b],parts)),2)
                self.assertEqual(prices[b]==MINIMA[b],(n==67)==(b==0))
            for e,v in zip('LMQH',(11,12,15,17)):
                if n==67 and e!='M':
                    continue
                self.assertLess(capacity(v-1,e),prices[1])
                self.assertLessEqual(prices[1],capacity(v,e))
                image = render(text,raw,e,v,segments(f'{n}-width-1.segments'))
                self.assertEqual(image,(OUT/f'{n}-{e}.png').read_bytes())
