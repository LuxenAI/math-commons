#!/usr/bin/env python3
"""Referee check of the theta rejections (choice of theta only; not a proof input): for every rejected theta'
in r+1..theta_r-1 the recorded witness W_k(x) of ECT(mu,b) is recomputed exactly from the definition
(Cox-de Boor values, derivative formula, Fraction elimination) and must equal the record and be < 0.
Usage: python3 -I -B ref_threshold.py CERTS"""
import sys, json, os
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_ect as R
ok_all = True
for (r, th) in [(10, 17), (11, 19), (12, 22), (13, 24), (14, 26)]:
    t = json.load(open(f"{sys.argv[1]}/threshold_r{r}.json"))
    rej = t["rejected"]
    ok = t["candidate"] == th and [e["theta"] for e in rej] == list(range(r + 1, th))
    for e in rej:
        mu, b, k, x = e["mu"], e["b"], e["k"], Fraction(e["x"])
        ok &= (b == e["theta"] + r - mu) and 0 < x < b and 1 <= k <= mu
        v = R.W_direct(b, k, x)
        ok &= v < 0 and v == Fraction(e["W_k(x)"]) and e["sign"] == -1
    ok_all &= ok
    print(("[PASS] " if ok else "[FAIL] ") + f"threshold r={r}: rejected theta' = {r+1}..{th-1} ({len(rej)} witnesses, all at stage mu={sorted(set(e['mu'] for e in rej))}); every W_k(x) recomputed exactly, equal and < 0; candidate {th}")
print("REF THRESHOLD: " + ("ALL PASS" if ok_all else "FAIL"))
sys.exit(0 if ok_all else 1)
