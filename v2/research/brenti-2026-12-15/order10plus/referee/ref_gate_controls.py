#!/usr/bin/env python3
"""Negative controls for ref_gate.py's evaluator: (1) with one derivative column negated, H < 0 on every cell of
an item (the sign test can fail); (2) with a derivative column duplicated, H = 0 (the nonvanishing test can fail);
(3) one digest with a single altered value is not reproduced; (4) the chain (6,7) gate (10 items, 126 cells)
passes, matching GLUING-AE section 4.7 (the conclusion fails there only through (A)).
Usage: python3 -I -B ref_gate_controls.py"""
import sys, os, hashlib
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_gate as G
ok = True
# (1), (2) on H^(10,17)_2 cells, r=10 chain (mu=10, b=17, n0=3)
I = G.Item(10, 17, 3)
cl = G.cells(17, 3, 7)[:200]
neg = zero = 0
for c in cl:
    u = G.primary_u(c)
    I.dcols[1] = [-v for v in I.dcols[1]]
    h_neg = I.H(c, u)
    I.dcols[1] = [-v for v in I.dcols[1]]
    saved = I.dcols[1]; I.dcols[1] = I.dcols[0]
    h_zero = I.H(c, u)
    I.dcols[1] = saved
    neg += h_neg < 0
    zero += h_zero == 0
ok &= neg == len(cl) and zero == len(cl)
print(("[PASS] " if neg == len(cl) and zero == len(cl) else "[FAIL] ") + f"controls on H^(10,17)_2: negated derivative column gives H < 0 on {neg}/{len(cl)} cells; duplicated column gives H = 0 on {zero}/{len(cl)}")
# (3) digest sensitivity
I = G.Item(3, 24, 2)
lines = [(c, G.primary_u(c), I.H(c, G.primary_u(c))) for c in G.cells(24, 2, 1)]
s = "".join(",".join(map(str, c)) + "|" + ",".join(map(str, u)) + "|64|" + G.fmt_H(h) + "\n" for c, u, h in lines)
c0, u0, h0 = lines[0]
lines2 = [(c0, u0, h0 + Fraction(1, 10**60))] + lines[1:]
s2 = "".join(",".join(map(str, c)) + "|" + ",".join(map(str, u)) + "|64|" + G.fmt_H(h) + "\n" for c, u, h in lines2)
d1, d2 = hashlib.sha256(s.encode()).hexdigest(), hashlib.sha256(s2.encode()).hexdigest()
ok &= d1 != d2
print(("[PASS] " if d1 != d2 else "[FAIL] ") + "digest of H^(3,24)_1 changes when one value is perturbed by 1e-60")
# (4) chain (6,7): gate items mu=3..6, b = 13-mu, n0 = 2..mu-1
tot = 0; pos = 0; items = 0
for mu in range(3, 7):
    b = 13 - mu
    for n0 in range(2, mu):
        I = G.Item(mu, b, n0); items += 1
        for c in G.cells(b, n0, mu - n0):
            tot += 1; pos += I.H(c, G.primary_u(c)) > 0
good = items == 10 and tot == 126 and pos == 126
ok &= good
print(("[PASS] " if good else "[FAIL] ") + f"chain (6,7): {items} gate items, {tot} cells, H > 0 at {pos} primary points (as GLUING-AE section 4.7 / G1c records)")
print("REF GATE CONTROLS: " + ("ALL PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
