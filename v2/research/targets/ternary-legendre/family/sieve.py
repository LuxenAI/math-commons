"""Necessary integer conditions for arbitrary exceptional columns. Python 3.8+."""
from collections import defaultdict
from itertools import product
from math import gcd, isqrt


def column_types(p):
    # Majority symbol 1, two minority counts u <= v by relabeling.
    # Store the unordered mismatch total, number of minority positions,
    # twice the real part of the whole word sum, and |S - c|^2.
    by_mismatches = defaultdict(set)
    for t in range(2*p//3 + 1):
        for u in range(max(0, 2*t - p), t//2 + 1):
            v = t - u
            mismatch = t*(p - t) + u*v
            for j in range(3):
                counts = [p - t, u, v]
                counts[j] += 1  # -S is one of the three cube roots
                x, y, z = counts
                norm = x*x + y*y + z*z - x*y - x*z - y*z
                by_mismatches[mismatch].add((t, -2 if j == 0 else 1, norm))
    return by_mismatches


def row_norms(p):
    # Norm(x + y omega) >= 3 max(x^2, y^2) / 4.
    limit = isqrt(4*p//3)
    norms = {x*x - x*y + y*y for x, y in product(range(-limit, limit+1), repeat=2)}
    return [a for a in range(1, p+1, 3) if a in norms and p+1-a in norms]


def candidates(p, q, defect, types, norms):
    for m, left in types.items():
        other = defect*(p-1) - m
        if m > other or other not in types:
            continue
        for (t, s, n), (u, r, k) in product(left, types[other]):
            for a in norms:
                b, remainder = divmod(n, a)
                d, residual = divmod(k, p+1-a)
                if remainder or residual or max(b, d) > (q-1)**2:
                    continue
                error = 2*q*(p-1) + 2 + 2*p - 3*(t+u) - s - r - p*(b+d)
                gap = error**2 - 12*(t*t*b + u*u*d)
                if gap > 0 and gap**2 > 576*t*t*u*u*b*d:
                    continue
                yield (t, u, s, r, a, p+1-a, b, d)


def sweep(limit):
    for p in range(7, limit+1, 3):
        types = column_types(p)
        norms = row_norms(p)
        for defect in range(2, (p+3)//3):
            q = 2*p + 3 - 3*defect
            if q > p+2 and gcd(p, q) == 1:
                yield (p, q), set(candidates(p, q, defect, types, norms))


if __name__ == "__main__":
    results = dict(sweep(301))
    surviving = {key: rows for key, rows in results.items() if rows}
    if (len(results), len(surviving)) != (3407, 970):
        raise ValueError("unexpected scalar sweep totals")
    near = {key: rows for key, rows in surviving.items() if key[1] >= 2*key[0]-12}
    if near != {(7, 11): {(0, 3, -2, 1, 4, 4, 16, 4)},
                (19, 26): {(0, 9, -2, 1, 16, 4, 25, 25)}}:
        raise ValueError(f"unexpected endpoint profiles {near}")
    print(f"{len(results)} dimensions, {len(results)-len(surviving)} excluded by scalar conditions")
    print(f"Surviving dimensions with q >= 2p-12: {sorted(near)}")
