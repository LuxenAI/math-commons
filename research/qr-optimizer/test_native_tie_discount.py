"""Independent price and count checks for the length-sensitive 13-L cut."""
from itertools import product
from unittest import TestCase,main

from native_carry import prices
from native_tie_discount import WEIGHTS,possibilities,read


class Discount(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.a,cls.b,_,cls.labels,_=read(WEIGHTS)

    def test_counts(self):
        # A D cutoff alone gives the length lower bound from the
        # minimum aligned price and one mandatory Kanji cell.
        m,x=2721,2961
        r=(5*m-2*x-7482)//4
        n=(x-30*r+4+12)//13
        self.assertEqual((r,n),(50,113))
        self.assertEqual((self.p,self.a,self.b),(4148,278,840))
        self.assertEqual(self.p-13*(self.b-self.a),-3158)
        bound=self.b*m-self.a*x-3158*n
        self.assertEqual(bound,1105628)
        self.assertEqual((bound//self.b)+1,1317)
        rows=list(possibilities())
        self.assertEqual(max(self.b*M-self.a*P-3158*z for M,P,z,*_ in rows),bound)
        self.assertEqual((min(z for M,P,z,*_ in rows),max(z for M,P,z,*_ in rows)),(113,133))

    def test_header_joins(self):
        # Enumerate all assignments for undecided Hanzi positions.
        # Compute the direct minimum declaration and header bill
        # before comparing prefix/suffix charges.
        labels=((15,31),(26,20),(26,29),(29,29),(30,30),(30,31))
        self.assertTrue(set(labels)<=set(k for k,i,o in self.labels))
        join,extend=prices(self.a,self.b,1,1)
        def charge(word):
            prev=None
            value=0
            for item in word:
                prev,inc=extend(prev,item)
                value+=inc+self.p-13*(self.b-self.a)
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
            target=4*self.p+self.b*competing(word)-self.a*aligned(word)
            self.assertEqual(charge(word)[0],target,word)
            for cut in range(5):
                f,j=charge(word[:cut])
                g,s=charge(word[cut:][::-1])
                self.assertEqual(f+g-join(j,s),target,(word,cut))


if __name__=='__main__':
    main()
