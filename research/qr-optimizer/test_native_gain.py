"""Independent check of both directions of the length-and-gain price."""
from functools import cache
from itertools import groupby, product
from unittest import TestCase,main

from native_carry import certificate,prices
from native_gain import ROOT,SCALE,charge,extra


def header(mode):
    return 14 if mode==20 else 18


def direct(word):
    # Minimize declarations by enumerating all aligned Hanzi assignments.
    choices = [(p,) if p!=31 else (29,30) for _,p in word]
    runs = min((tuple(k for k,_ in groupby(z)) for z in product(*choices)),key=len)
    x = 13*len(word)+sum(12+header(k) for k in runs)
    segments = [(e,p==20) for e,p in word]
    declarations = sum(1 for _ in groupby(k[0] for k in segments))
    y = 13*len(word)+12*declarations+sum(14 if k else 18 for (_,k),_ in groupby(segments))
    return x,y,len(runs),runs.count(20)


def add(s,k):
    return (k[0],s[1]) if k[1]==31 and s and s[1]!=20 else k


def cost(word):
    last = None
    b = increment = 0
    for k in word:
        b += charge(last,k)
        increment += extra(last,k)
        last = add(last,k)
    return last,b,increment


A,B,_,LABELS,_ = certificate('weights',2,1)
KEYS = [None]+sorted({k for k,i,o in LABELS})
OLD_JOIN,_ = prices(A,B,2,1)


@cache
def gap(s,k,i,o):
    # Compute the old reverse offset directly and the new join with one
    # representative cell on each side.
    old = min(v-OLD_JOIN(j,k) for (j,a,b),v in LABELS.items() if (a,b)==(i,o))
    rebate = SCALE*(charge(None,k)-charge(s,k))
    return LABELS[s,i,o]-old-rebate


@cache
def lower(s,first,i,o):
    return min(gap(s,add(j,first),i,o) for j in KEYS)


class Gain(TestCase):
    def test_short_words(self):
        letters = ((20,20),(29,20),(20,29),(29,29),(30,30),(29,31))
        for n in range(1,6):
            for word in product(letters,repeat=n):
                x,y,r,k = direct(word)
                expected = 25*n+y-x
                inc = 86*(n-r)+12*k
                self.assertEqual(SCALE*expected,888*(5*y-2*(x+2*r)+inc))
                for branch in (word,reversed(word)):
                    self.assertEqual(cost(branch)[1:],(expected,inc))

    def test_join_bounds(self):
        for s,i,o in LABELS:
            for first in KEYS[1:]:
                self.assertGreaterEqual(lower(s,first,i,o),0)
                for rest in KEYS:
                    k = add(rest,first)
                    self.assertGreaterEqual(gap(s,k,i,o),lower(s,first,i,o))

    def test_witness_cuts(self):
        # Check all cuts of an actual route, including both empty sides.
        word = []
        from native_limit import pages
        for line in (ROOT/'native_gain_witness.txt').read_text(encoding='utf8').splitlines():
            _,e,m,w = line.split()
            choices = pages(int(m),bytes.fromhex(w))
            word.append((int(e),31 if len(choices)>1 else choices[0]))
        for n in range(len(word)+1):
            s,b,_ = cost(word[:n])
            k,c,_ = cost(reversed(word[n:]))
            rebate = charge(None,k)-charge(s,k) if s and k else 0
            self.assertEqual(b+c-rebate,1967)


if __name__=='__main__':
    main()
