"""Check the odd part obstruction independently of any saved profiles."""
from collections import Counter
from itertools import combinations


def orbit(s):
    return min(sum(1 << ((i-j) % 19) for i in s) for j in s)


def shadows():
    seen = set()
    for rest in combinations(range(1, 19), 4):
        s = (0,) + rest
        code = orbit(s)
        if code not in seen:
            seen.add(code)
            yield [Counter(orbit(t) for t in combinations(s, j)) for j in (2, 3, 4)]


def search(rows, h, mass, lower):
    # Number of 5-orbits, their total absolute coefficient, and mass left at level 3.
    # Encode each shadow by a bitset so taking unions is cheap.
    labels = {}
    masks = [[sum(1 << labels.setdefault(code, len(labels)) for code in level)
              for level in row] for row in rows]
    limits = ((10*mass+3*lower)//8, (10*mass+lower)//4, (5*mass)//2)

    def visit(start, chosen, unions):
        if len(chosen) == h:
            for heavy in (chosen if h == 3 else [None]):
                pairs, triples, fours = (Counter() for _ in range(3))
                for i in chosen:
                    for out, counts in zip((pairs, triples, fours), rows[i]):
                        out.update(counts)
                        if i == heavy:
                            out.update(counts)
                if any(c % 2 for c in fours.values()):
                    continue
                if sum(max(0, 4-c) for c in triples.values()) > lower:
                    continue
                if sum(max(0, 8-c) for c in pairs.values()) > 3*lower:
                    continue
                yield chosen
            return
        for i in range(start, len(rows)):
            a, b, c = masks[i]
            x, y, z = unions
            if (bin(a | x).count("1") <= limits[0] and
                    bin(b | y).count("1") <= limits[1] and
                    bin(c | z).count("1") <= limits[2]):
                yield from visit(i+1, chosen + [i], (a | x, b | y, c | z))
    return list(visit(0, [], (0, 0, 0)))


if __name__ == "__main__":
    rows = list(shadows())
    if len(rows) != 612:
        raise ValueError("wrong number of 5-set orbits")
    for h, mass, lower in ((2, 2, 4), (3, 4, 0), (4, 4, 2), (6, 6, 0)):
        vals = search(rows, h, mass, lower)
        if vals:
            raise ValueError((h, vals[0]))
        print(f"{h} occupied 5-set orbits, no possible odd part")
