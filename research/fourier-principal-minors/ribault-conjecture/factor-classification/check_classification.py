"""Enumerate all signed-row candidates for diagonal ternary automorphisms.

Run python3 check_classification.py [max_order] (default 11, supports 2..12).
The calculation uses F_55441, with a verified primitive M-th root of unity.
All anchor denominators are units (Vandermonde). Thus every possible complex
signed row match specializes to a signed row match here, and a rejected
candidate is excluded over C. Positive cases are identified explicitly with
the rotations and global signs, which work over C by change of variables.
No geometric extremum test or claimed classification is used to reject rows.
"""

from itertools import combinations
from math import isqrt
import sys


PRIME = 55441  # 1 + 2 * lcm(1,...,12)


def primitive_root_of_order(m):
    assert (PRIME - 1) % m == 0
    for a in range(2, PRIME):
        w = pow(a, (PRIME - 1) // m, PRIME)
        if pow(w, m, PRIME) == 1 and all(pow(w, j, PRIME) != 1 for j in range(1, m)):
            return w
    raise AssertionError("root of requested order was not found")


def next_compound(m, n, powers, old_sets, old_rows):
    """Laplace expansion on the first row, using the previous compound."""
    subsets = list(combinations(range(m), n))
    old_index = {s: i for i, s in enumerate(old_sets)}
    plans = [[(e, old_index[s[:j] + s[j + 1:]], (-1)**j)
              for j, e in enumerate(s)] for s in subsets]
    rows = []
    for k in subsets:
        prev = old_rows[old_index[k[1:]]]
        first = [powers[k[0] * e % m] for e in range(m)]
        rows.append(tuple(sum(sign * first[e] * prev[i] for e, i, sign in plan) % PRIME
                          for plan in plans))
    return subsets, rows


def negate(row):
    return tuple((-x) % PRIME for x in row)


def check_order(m):
    w = primitive_root_of_order(m)
    powers = [pow(w, e, PRIME) for e in range(m)]
    old_sets, old_rows = [()], [(1,)]
    candidates = survivors = 0
    for n in range(1, m):
        subsets, rows = next_compound(m, n, powers, old_sets, old_rows)
        old_sets, old_rows = subsets, rows
        # The source anchor is K0={0,...,n-1}. All its entries are units.
        assert subsets[0] == tuple(range(n)) and all(rows[0])
        divisors = [pow(x, -1, PRIME) for x in rows[0]]
        signed = {v: i for i, row in enumerate(rows) for v in (row, negate(row))}
        assert len(signed) == 2 * len(rows)
        actual = set()
        for target in rows:
            # Test the positive anchor sign. The negative gives the global negation.
            c = tuple(x * inv % PRIME for x, inv in zip(target, divisors))
            if 0 in c:
                continue
            seen = set()
            for row in rows:
                image = tuple(x * y % PRIME for x, y in zip(row, c))
                row_id = signed.get(image)
                if row_id is None or row_id in seen:
                    break
                seen.add(row_id)
            else:
                actual.update((c, negate(c)))
        sums = [sum(e) for e in subsets]
        rotations = {tuple(s * powers[t * degree % m] % PRIME for degree in sums)
                     for t in range(m) for s in (1, -1)}
        assert actual == rotations and len(actual) == 2 * m, (m, n)
        candidates += 2 * len(subsets)
        survivors += len(actual)
    return candidates, survivors


def main():
    maximum = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    if not 2 <= maximum <= 12:
        raise SystemExit("max_order must be between 2 and 12")
    assert all(PRIME % x for x in range(2, isqrt(PRIME) + 1))
    total = retained = 0
    print("M  values_of_N  signed_candidates  surviving_signed_rotations")
    for m in range(2, maximum + 1):
        n_candidates, n_survivors = check_order(m)
        print(f"{m:2} {m - 1:12} {n_candidates:18} {n_survivors:26}", flush=True)
        total += n_candidates
        retained += n_survivors
    print(f"All cases passed: {total} candidates, {retained} rotations with signs,"
          f" {total - retained} rejected.")


if __name__ == "__main__":
    main()
