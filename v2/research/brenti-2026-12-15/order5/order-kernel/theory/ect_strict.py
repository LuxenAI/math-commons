"""Certify W_{k,a}(x) > 0 for all x in the OPEN interval (0,a), k=1..m  (=> {M_a..M_{a+m-1}} is an ECT-system on (0,a)).
On each unit piece [j,j+1] (j=0..a-1) W is a polynomial in u; we subdivide [0,1] until every leaf has all
Bernstein coefficients >= 0 (and not all 0)  => W>0 on the open leaf;  and we check W>0 exactly at every leaf
endpoint except x=0 and x=a.  Requires a >= m+1 (then every M_{a+i} is C^{m-1}, so W is continuous at knots)."""
import sys
from fractions import Fraction as F
from wronsk3 import Wpoly, bernstein, split, horner
def certify_piece(p, j, a, depth=40):
    stack = [(bernstein(p), F(0), F(1), 0)]
    leaves = 0
    while stack:
        b, lo, hi, d = stack.pop()
        if min(b) >= 0 and max(b) > 0:
            leaves += 1
            for x in (lo, hi):
                X = j + x
                if X == 0 or X == a: continue
                if horner(p, x) <= 0: return False, f"W({X})<=0"
            continue
        if d >= depth: return False, f"undecided near {j+lo}"
        L, R = split(b); mid = (lo + hi) / 2
        stack += [(L, lo, mid, d + 1), (R, mid, hi, d + 1)]
    return True, leaves
m, a = int(sys.argv[1]), int(sys.argv[2])
assert a >= m + 1
ok_all = True
for k in range(1, m + 1):
    tot = 0
    for j in range(a):
        ok, info = certify_piece(Wpoly(k, a, j), j, a)
        if not ok:
            print(f"k={k} a={a}: FAILED on piece {j}: {info}"); ok_all = False; break
        tot += info
    else:
        print(f"k={k} a={a}: W_k > 0 on (0,{a}) certified ({tot} Bernstein leaves)")
print("ECT on (0,a):", "CERTIFIED" if ok_all else "NOT certified")
