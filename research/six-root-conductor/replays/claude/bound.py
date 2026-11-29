"""Combine the single-class maxima S(n) into the bound B(n) >= |PG(X)|.

Class reduction (README, Lemma 5): if a shortest n-term X has at least two
classes, then |PG(X)| <= prod over orbits O of |O| * B(n_O), where the orbits
of the class action have sizes s_O, the classes in O have n_O terms each, and
sum_O s_O * n_O = n.  With a single class, |PG(X)| <= S(n).

Refinement used for n = 6: two fixed classes of three terms.  If both have
|PG| = 4, both are rotations of multisets in mu_30 with ratio conductor 15 or
30 (checked below from core_results.json), so PG_0 embeds in Gal(Q(mu_30)/Q)
inside a group of order 4.  Hence that structure gives at most
max(4, 4 * 3, 3 * 3) = 12.
"""

import json
from functools import lru_cache

with open("core_results.json") as f:
    core = json.load(f)


def single_class_max(n):
    line = core["summary"][str(n)]
    return max(v[0] for v in line.values())


def structures(n, max_part=None):
    """Multisets of (s, m) pairs with sum s*m = n, as sorted tuples."""
    pairs = sorted(((s, m) for s in range(1, n + 1) for m in range(1, n + 1) if s * m <= n),
                   reverse=True)

    def rec(rem, start):
        if rem == 0:
            yield ()
            return
        for i in range(start, len(pairs)):
            s, m = pairs[i]
            if s * m <= rem:
                for rest in rec(rem - s * m, i):
                    yield ((s, m),) + rest
    yield from rec(n, 0)


def main():
    S = {}
    for n in range(1, 7):
        S[n] = single_class_max(n)
        th = core["thresholds"][str(n)]
        if S[n] == 0:
            S[n] = th - 1  # nothing reached the threshold: an upper bound
    print("single-class maxima S(n) (threshold - 1 where none reached it):", S)

    # 3-term configurations with |PG| = 4: their ratio conductors
    m3 = sorted({r["M"] for r in core["at_threshold"] if r["n"] == 3 and r["order"] == 4})
    print("ratio conductors of 3-term configurations with |PG| = 4:", m3)
    assert set(m3) <= {15, 30}

    B = {}
    for n in range(1, 7):
        best_multi, arg = 0, None
        for st in structures(n):
            if sum(s for s, m in st) < 2:
                continue
            val = 1
            for s, m in st:
                val *= s * B[m]
            if st == ((1, 3), (1, 3)):
                val = max(4, 4 * 3, 3 * 3)  # refinement, see docstring
            if val > best_multi:
                best_multi, arg = val, st
        B[n] = max(S[n], best_multi)
        print(f"n = {n}: S = {S[n]}, multi-class bound = {best_multi} (attained by {arg}), B = {B[n]}")
    print("Therefore d(5) <= %d and d(6) <= %d." % (B[5], B[6]))


if __name__ == "__main__":
    main()
