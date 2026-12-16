#!/usr/bin/env python3
"""referee2 round1 extras. Run from order6-kernel:  python3 -I -B referee2/round1/ref2_extra.py
X1  number of admissible pairs (alpha, beta) of m-subsets of {0..12}, m = 2..6 (addendum: 1,337,128)
X2  negative control for ref2_leaf.py on (6,8): the subdivided top with the fewest single-leaf minors,
    treated as one leaf, must contain a negative minor (so the split is needed).
"""
import itertools, json, math, runpy, sys
from fractions import Fraction as F
tot = 0
for m in range(2, 7):
    S = list(itertools.combinations(range(13), m))
    tot += sum(1 for a in S for b in S if all(b[s] <= a[s] for s in range(m)))
print("X1 %s : admissible pairs of m-subsets of {0..12}, m=2..6: %d" % ("PASS" if tot == 1337128 else "FAIL", tot))
cert = json.load(open("cert_m6_a8.json"))
sub = [i for i, c in enumerate(cert["tree"]) if c != [-1]]
def groups(t):
    g = []; st = 0
    for l in range(1, 7):
        if l == 6 or t[l] != t[st]:
            g.append(l - st); st = l
    return g
best = min(sub, key=lambda i: math.prod(math.comb(13, r) for r in groups(cert["tops"][i])))
top = tuple(cert["tops"][best])
sys.argv = ["x", "1"]
# reuse the Bernstein/minor code of ref2_leaf.py without its main checks: exec only the definitions
src = open("referee2/round1/ref2_leaf.py").read()
defs = src.split("# ---------------------------------------------------------------- negative control (6,7)")[0]
ns = {"__name__": "ref2_leaf_defs"}
exec(compile(defs, "ref2_leaf_defs", "exec"), ns)
lf = tuple((c, 0, 0) for c in top)
cols = ns["leaf_cols"](lf)
neg = None; n = 0
for J in ns["all_J"](lf):
    n += 1
    d = ns["minor"](cols, J)
    if d < 0:
        neg = (J, d); break
print("X2 %s : subdivided top #%d %s (%d minors as a single leaf): first negative minor %s after %d minors" % ("PASS" if neg else "FAIL", best, top, math.prod(math.comb(13, r) for r in groups(top)), neg, n))
