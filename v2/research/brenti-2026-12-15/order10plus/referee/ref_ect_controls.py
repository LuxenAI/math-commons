#!/usr/bin/env python3
"""Negative controls for ref_ect.py: chains known to fail ECT at their top item must be rejected by the same
functions, and the failing value must be an exact negative W_k at a rational point (recomputed by the
independent Cox-de Boor route). Usage: python3 -I -B ref_ect_controls.py"""
import sys
from fractions import Fraction
sys.path.insert(0, __import__("os").path.dirname(__file__))
import ref_ect as R

def item_status(mu, b):
    bad = []
    Sk = {}
    for j in range(b):
        f = [R.piece_poly(b + i, j) for i in range(mu)]
        A = []
        for rr in range(mu):
            A.append(f[:]); f = [g.derivative() for g in f]
        mins = R.leading_minors(A)
        for k in range(1, mu + 1):
            Sk[(j, k)] = mins[k - 1]
    for k in range(1, mu + 1):
        for j in range(b):
            ok, code, leaves, splits = R.certify(Sk[(j, k)], interior_left=(j > 0))
            if not ok:
                bad.append((k, j))
    return bad, Sk

allok = True
for (mu, b, wit) in [(6, 7, Fraction(57, 32)), (7, 10, Fraction(9, 4))]:
    bad, Sk = item_status(mu, b)
    j = int(wit); t = wit - j
    from math import factorial
    sc = 1
    for i in range(mu): sc *= factorial(b + i - 1)
    v1 = R.val(Sk[(j, mu)], t) / sc
    v2 = R.W_direct(b, mu, wit)
    ok = bool(bad) and v1 == v2 and v2 < 0
    allok &= ok
    print(("[PASS] " if ok else "[FAIL] ") + f"control ECT({mu},{b}): rejected pieces {bad[:6]}; W_{mu}({wit}) = {float(v2):.3e} < 0 (two routes equal: {v1 == v2})")
# lower items of these chains pass
for (mu, b) in [(5, 8), (4, 9), (6, 11)]:
    bad, _ = item_status(mu, b)
    allok &= not bad
    print(("[PASS] " if not bad else "[FAIL] ") + f"control ECT({mu},{b}) (lower stage of a control chain) accepted")
print("REF ECT CONTROLS: " + ("ALL PASS" if allok else "FAIL"))
sys.exit(0 if allok else 1)
