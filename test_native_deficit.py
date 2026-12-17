"""Independent checks on deficit pricing and the first alignment merge."""
from collections import defaultdict
from itertools import product
from unittest import TestCase,main

from native_deficit import labels


PAGES = {0:set(),20:{20},29:{29},30:{30},31:{29,30}}


def deficit(word):
    prior = 0
    d = k = 0
    for flag in word:
        if prior and (prior==20)==(flag==20) and (prior==flag or 31 in (prior,flag)):
            d += 1
            if flag!=31:
                prior = flag
        else:
            k += flag==20
            prior = flag
    return d,k


class Check(TestCase):
    def test_optimal_aligned_pricing(self):
        for n in range(1,7):
            for word in product((20,29,30,31),repeat=n):
                # Exhaust actual page choices, without a boundary flag.
                values = []
                for pages in product(*(PAGES[i] for i in word)):
                    runs = [a for a,b in zip(pages,(0,)+pages) if a!=b]
                    values.append(13*n+30*len(runs)-4*runs.count(20))
                d,k = deficit(word)
                self.assertEqual(min(values),43*n-30*d-4*k)
                self.assertEqual(deficit(word[::-1]),(d,k))
                for cut in range(1,n):
                    a,b = deficit(word[:cut])
                    c,e = deficit(word[cut:])
                    self.assertGreaterEqual(d,a+c)
                    self.assertGreaterEqual(30*d+4*k,30*(a+c)+4*(b+e))

    def test_two_merges(self):
        # Without a merge, neighboring page sets must be disjoint.
        # Store tuples on both sides of the cut, with no fingerprints.
        left,right = defaultdict(list),defaultdict(list)
        for p,c,r,x,y,flag in labels():
            out = (x,y) if y else (x,) if x else ()
            left[p,c].append((r,out,flag))
            right[r,out].append((p,c,flag))
        front = [(0,(177,),31)]
        reached = set(front)
        exits = set()
        for p,q,i in front:
            self.assertTrue(p or q)
            for r,out,j in left[p,q[0] if q else 0]:
                item = r,q[1:]+out,j
                if PAGES[i]&PAGES[j]:
                    exits.add(item[:2])
                elif item not in reached:
                    reached.add(item)
                    front.append(item)
        back = [(0,(),0)]
        reached = set(back)
        for r,q,j in back:
            for n in range(max(0,len(q)-2),len(q)+1):
                for p,c,i in right[r,q[n:]]:
                    if (not c and n) or PAGES[i]&PAGES[j]:
                        continue
                    item = p,((c,)+q[:n] if c else ()),i
                    if item not in reached:
                        reached.add(item)
                        back.append(item)
        self.assertEqual((len(front),len(exits),len(back)),(344,301,20))
        self.assertTrue(exits.isdisjoint(item[:2] for item in back))


if __name__=='__main__':
    main()
