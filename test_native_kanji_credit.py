"""Independent checks for the aligned Kanji run credit."""
from itertools import product
from unittest import TestCase,main

from native_carry import prices
from native_kanji_credit import WEIGHTS,read


class Credit(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.a,cls.b,_,cls.labels,_=read(WEIGHTS)

    def test_charge(self):
        self.assertEqual((self.p,self.a,self.b),(111005,62160,4440))
        # The dot cycle has B = 0 and contains no Kanji.
        self.assertEqual(self.p*12+self.b*(216-516),60)
        # Every unshifted cell contributes a positive lower bound.
        self.assertEqual(self.p-self.a,11*self.b+5)

    def test_header_joins(self):
        # Enumerate all assignments for undecided Hanzi positions.
        # Compute the direct minimum declaration and header bill
        # before comparing prefix/suffix charges.
        labels=((15,31),(26,20),(26,29),(29,29),(30,30),(30,31))
        self.assertTrue(set(labels)<=set(k for k,i,o in self.labels))
        base,extend=prices(self.b,self.b,1,1)
        def charge(word):
            prev=None
            value=0
            for item in word:
                enter=item[1]==20 and (prev is None or prev[1]!=20)
                prev,inc=extend(prev,item)
                value+=inc+self.p-self.a*enter
            return value,prev
        def competing(word):
            total=0
            page=kanji=None
            for e,w in word:
                if page!=e:
                    total+=12
                if page!=e or kanji!=(w==20):
                    total+=14 if w==20 else 18
                page,kanji=e,w==20
            return total
        def aligned(word):
            return min(sum((26 if a==20 else 30) for a,b in zip(pages,(None,)+pages)
                           if a!=b)
                       for pages in product(*((29,30) if w==31 else (w,) for e,w in word)))
        for word in product(labels,repeat=4):
            k=sum(z==20 and (i==0 or word[i-1][1]!=20) for i,(e,z) in enumerate(word))
            target=4*self.p+self.b*(competing(word)-aligned(word))-self.a*k
            self.assertEqual(charge(word)[0],target,word)
            for cut in range(5):
                f,j=charge(word[:cut])
                g,s=charge(word[cut:][::-1])
                merged=j is not None and s is not None and j[1]==s[1]==20
                self.assertEqual(f+g-base(j,s)+self.a*merged,target,(word,cut))


if __name__=='__main__':
    main()
