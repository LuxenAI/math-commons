#!/usr/bin/env python3
"""Count of admissible pairs (beta <= alpha elementwise) of r-subsets of {0..n-1}, by a prefix-count DP
(beta <= alpha  iff  #{beta <= t} >= #{alpha <= t} for all t). Compared with the addendum's census table.
Usage: python3 -I -B ref_census_counts.py"""
from math import comb
claimed = {10: 2186184, 11: 4504864, 12: 8836464, 13: 16604784, 14: 30046752}
ok = True
def count(n, r):
    dp = {(0, 0): 1}            # (#alpha chosen, #beta chosen) with #beta >= #alpha on every prefix
    for t in range(n):
        nd = {}
        for (a, b), v in dp.items():
            for da in (0, 1):
                for db in (0, 1):
                    A, B = a + da, b + db
                    if A <= r and B <= r and B >= A:
                        nd[(A, B)] = nd.get((A, B), 0) + v
        dp = nd
    return dp.get((r, r), 0)
for r in range(10, 15):
    c = count(r + 5, r)
    tot = comb(r + 5, r) ** 2
    good = c == claimed[r]
    ok &= good
    print(("[PASS] " if good else "[FAIL] ") + f"r={r}: window {{0..{r+4}}}: {tot} pairs, admissible {c}, inadmissible {tot - c} (addendum: {claimed[r]})")
# also the referee's own census windows {0..rho+3}
for rho, seen in [(8, 70785), (9, 143143), (10, 273273), (11, 496860)]:
    c = count(rho + 4, rho)
    ok &= c == seen
    print(("[PASS] " if c == seen else "[FAIL] ") + f"rho={rho}: window {{0..{rho+3}}}: DP admissible {c} = direct census {seen}")
print("CENSUS COUNTS: " + ("ALL PASS" if ok else "FAIL"))
