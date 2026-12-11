"""Enumerate all blocks through weight six fixed by f -> (Uf)* at period 53."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import runpy

FIELD = runpy.run_path(str(Path(__file__).with_name("binary-unitary-affine-color53-field.py")))
EXCEPTION = 175925667430658
SIX = {4228170, 281543713034752}


def sites(mask, p):
    return [i for i in range(p) if mask & (1 << i)]


def columns(u, p):
    # At position i, the column of (1+L) at j contributes U_{-i-j}
    # along with the diagonal. Fixed masks have zero column sum.
    return [(1 << j) ^ sum(1 << ((-i-j) % p) for i in sites(u, p)) for j in range(p)]


def short_words(u, p):
    col = columns(u, p)
    parts = [defaultdict(list) for _ in range(4)]
    parts[0][0].append(0)
    for size in range(1, 4):
        for subset in combinations(range(p), size):
            syndrome = mask = 0
            for i in subset:
                syndrome ^= col[i]
                mask |= 1 << i
            parts[size][syndrome].append(mask)
    words = set()
    for weight in range(1, 7):
        first = parts[weight // 2]
        second = parts[(weight+1) // 2]
        for syndrome in first.keys() & second.keys():
            for a in first[syndrome]:
                for b in second[syndrome]:
                    # Take the smallest half first; every set has one such split.
                    if a < (b & -b):
                        words.add(a | b)
    return words


def main():
    require = FIELD["require"]
    # Exhaust all 2^11 subsets for a five-site binary unit at period 11.
    p = 11
    u = sum(1 << j for j in {i*i % p for i in range(1, p)})
    literal = set()
    for m in range(1, 1 << p):
        if m.bit_count() > 6:
            continue
        image = 0
        for j in sites(m, p):
            for i in sites(u, p):
                image ^= 1 << ((-i-j) % p)
        if image == m:
            literal.add(m)
    require(literal and short_words(u, p) == literal, "period-11 powerset control")

    for u in FIELD["census_units"]():
        found = short_words(u, 53)
        require(found == (SIX if u == EXCEPTION else set()), "short fixed masks")
        for c in sorted(found):
            subset = sites(c, 53)
            require(all((2*sum(t)-sum(subset)) % 53 for t in combinations(subset, 3)),
                    "equal-sum triples")
            print(f"U={u} weight-six sites={subset} balanced moment-zero signings=0")
    print("Seven support classes checked.")


if __name__ == "__main__":
    main()
