"""Certify the one-coset projective bounds in characteristic zero. Python 3.9+."""
import sys
from collections import defaultdict
from itertools import combinations, combinations_with_replacement
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evidence"))
from primitive_twelve import encoded_roots, units


def symmetry_candidates(n, unit, length, anchors):
    """Solve sigma(B) = zeta**shift * B for anchored multisets, with repetitions."""
    roots = encoded_roots(n)
    norm_exponent = 0
    power = 1
    while True:
        norm_exponent += power
        power = power * unit % n
        if power == 1:
            break

    for shift in range(0, n, n // gcd(n, norm_exponent)):
        delta = [roots[unit * e % n] - roots[(e + shift) % n] for e in range(n)]
        pairs = defaultdict(list)
        for a, b in combinations_with_replacement(range(n), 2):
            pairs[delta[a] + delta[b]].append((a, b))
        for anchor in anchors:
            target = -delta[0] - delta[anchor]
            if length == 5:
                for a in range(n):
                    for b, c in pairs.get(target - delta[a], ()):
                        if a <= b:
                            yield (0, anchor, a, b, c)
            elif length == 6:
                for subtotal, first_pairs in pairs.items():
                    last_pairs = pairs.get(target - subtotal, ())
                    for a, b in first_pairs:
                        for c, d in last_pairs:
                            if b <= c:
                                yield (0, anchor, a, b, c, d)
            else:
                raise ValueError("This certificate covers lengths five and six.")


def polygon_masks(n):
    """Precompute the regular prime polygons through each root."""
    near = []
    large = []
    for e in range(n):
        neighbors = {((e + j * (n // p)) % n) for p in (2, 3) for j in range(1, p)}
        near.append(sum(1 << x for x in neighbors))
        polygons = []
        for p in (5, 7):
            if n % p == 0:
                vertices = [(e + j * (n // p)) % n for j in range(p)]
                polygons.append((sum(1 << x for x in vertices), p // 2))
        large.append(polygons)
    return near, large


def shortens(terms, near, large):
    support = 0
    for t in terms:
        support |= 1 << t
    if any(support & near[t] for t in terms):
        return True
    return any(bin(support & polygon).count("1") > half
               for t in terms for polygon, half in large[t])


def certify(n, unit, length, anchors, limit):
    roots = encoded_roots(n)
    automorphisms = units(n)
    degrees = {m: len(units(m)) for m in range(1, n + 1) if n % m == 0}
    near, large = polygon_masks(n)
    # Conjugates of |B|^2 are indexed up to complex conjugation.
    squared_rows = [[roots[u * t % n] + roots[-u * t % n] for t in range(n)]
                    for u in automorphisms if u <= n // 2]
    positions = list(combinations(range(length), 2))
    rotations = [[roots[(e + a) % n] for a in range(n)] for e in range(n)]
    conjugates = [[roots[e * u % n] for u in automorphisms] for e in range(n)]
    visits = retained = full = largest = 0
    for terms in symmetry_candidates(n, unit, length, anchors):
        visits += 1
        if shortens(terms, near, large):
            continue
        retained += 1
        degree = degrees[n // gcd(n, *terms)]
        if degree <= limit:
            continue
        differences = [terms[i] - terms[j] for i, j in positions]
        images = set()
        for row in squared_rows:
            # This is a linear evaluation of |B|^2 minus its constant diagonal.
            images.add(sum(row[d] for d in differences))
            if len(images) * limit >= degree:
                break
        else:
            full += 1
            phases = set(map(sum, zip(*(rotations[e] for e in terms))))
            if 0 in phases:
                raise ValueError(("zero survived the shortening filter", terms))
            fixed = sum(z in phases for z in map(sum, zip(*(conjugates[e] for e in terms))))
            order, remainder = divmod(fixed * degree, len(automorphisms))
            if remainder or order > limit:
                raise ValueError(("projective bound failed", n, unit, terms, order, remainder))
            largest = max(largest, order)
    return visits, retained, full, largest


# (ambient order, compulsory unit, length, anchors, claimed bound, expected counts)
CASES = [
    (210, 169, 5, (1, 2, 3, 6), 12, (20912, 6616, 2, 12)),
    (210, 169, 6, (1, 2, 3, 6), 8, (433536, 97944, 74, 8)),
    (210, 151, 6, (1, 2, 3, 6), 8, (92316, 2554, 74, 6)),
    (42, 25, 6, (1, 2), 8, (3120, 56, 10, 6)),
]


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to retain the arithmetic helper's self-checks.")
    assert pow(43, 2, 210) == 169 and pow(169, 2, 210) == 1
    assert pow(17, 4, 210) == 151 and pow(151, 3, 210) == 1
    assert 151 % 42 == 25
    print("order unit length matches after_polygon full_stabilizers max_among_full")
    for n, unit, length, anchors, limit, expected in CASES:
        counts = certify(n, unit, length, anchors, limit)
        if counts != expected:
            raise ValueError(("counts changed", n, unit, length, counts, expected))
        print(n, unit, length, *counts)


if __name__ == "__main__":
    main()
