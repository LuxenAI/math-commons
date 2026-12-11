"""Identify the 11-position hopping word in the published 12-point design."""
from collections import Counter
from itertools import combinations, product

P = 11
INF = 11
BASE = ((0, 1, 3, 7), (2, 4, 9, 10), (5, 6, 8, INF))
WITNESS = "02210011212"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def move(block, a, b):
    return frozenset(INF if x == INF else (a*x+b) % P for x in block)


def check():
    orbits = [tuple(move(block, 1, b) for b in range(P)) for block in BASE]
    blocks = set().union(*orbits)
    pairs = Counter(pair for block in blocks for pair in combinations(sorted(block), 2))
    need(len(blocks) == 33 and set(map(len, blocks)) == {4}, "block sizes")
    need(len(pairs) == 66 and set(pairs.values()) == {3}, "pair incidence")
    starters = {frozenset(triple) for triple in product(*orbits)
                if len(set().union(*triple)) == 12}
    given = {frozenset(move(block, 1, b) for block in BASE) for b in range(P)}
    need(starters == given and len(starters) == 11, "invariant resolutions")
    target = frozenset(frozenset(i for i, v in enumerate(WITNESS) if v == digit)
                       for digit in "012")
    maps = [(a, b) for a in range(1, P) for b in range(P)
            if frozenset(move([x for x in c if x != INF], a, b) for c in BASE) == target]
    need(len(maps) == 1, "affine match to the census")
    print("33 blocks, 66 point pairs of multiplicity three, 11 developing classes")
    print("map from published positions to witness positions", *maps[0])


if __name__ == "__main__":
    check()
