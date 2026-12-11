"""Verify distances' witnesses, and optionally the two C++ orbit catalogs."""
import argparse
from collections import Counter

WITNESSES = {
    5: (3, "01210"),
    11: (5, "01100003302"),
    53: (15, "01301000300000100022100200020030002000010000300000200"),
    59: (14, "31000030000001000020003030000000202000300001000000200001200"),
}
PRODUCT = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
CONJ = (0, 1, 3, 2)


def trimmed(poly):
    while poly and not poly[-1]:
        poly.pop()
    return poly


def remainder(poly, divisor):
    poly = trimmed(poly[:])
    inv = (0, 1, 3, 2)[divisor[-1]]
    while len(poly) >= len(divisor):
        term = PRODUCT[poly[-1]][inv]
        offset = len(poly) - len(divisor)
        for j, coefficient in enumerate(divisor):
            poly[offset + j] ^= PRODUCT[term][coefficient]
        trimmed(poly)
    return poly


def factor(p):
    squares = {j*j % p for j in range(1, p)}
    # A direct polynomial gcd over GF(4), independent of the C++ word syndrome.
    a = [1] * p
    b = [2] + [int(i in squares) for i in range(1, p)]
    while trimmed(b):
        a, b = b, remainder(a, b)
    monic = [PRODUCT[c][(0, 1, 3, 2)[a[-1]]] for c in a]
    assert len(monic) == (p+1)//2
    return monic


def check_witnesses():
    for p, (distance, word) in WITNESSES.items():
        coeffs = list(map(int, word))
        assert len(coeffs) == p and sum(bool(c) for c in coeffs) == distance
        assert not remainder(coeffs, factor(p))


def masses():
    # Zurel et al., Table 4, shortened [53,26]. Every extended weight is even.
    result = {16: 196365, 18: 1008696, 20: 94594188}
    for j in (16, 18, 20):
        result[j-1], rem = divmod(result[j] * j, 54-j)
        assert not rem
    return {w: n for w, n in result.items() if w <= 19}


def images(support, p, squares):
    """All centered masks under multiplier/Frobenius and scalar."""
    result = set()
    for u in range(1, p):
        words = [(i*u % p, c if u in squares else CONJ[c]) for i, c in support]
        masks = [sum(1 << i for i, c in words if c == letter) for letter in (1, 2, 3)]
        a, b, c = masks
        result.update(((a|c, b|c), (b|c, a|b), (a|b, a|c)))
    return result


def verify_catalog(path, p):
    defining = factor(p)
    squares = {j*j % p for j in range(1, p)}
    populations = Counter()
    orbits = Counter()
    keys = set()
    summary = {}
    radius_replayed = False
    for line in path:
        fields = line.split()
        if not fields:
            continue
        if fields[0] == "orbit":
            record = {k: int(v) for k, v in (t.split("=") for t in fields[1:])}
            a, b = record["a"], record["b"]
            assert a < 1 << p and b < 1 << p and record["p"] == p
            coeffs = [((a >> i) & 1) + 2*((b >> i) & 1) for i in range(p)]
            support = [(j, c) for j, c in enumerate(coeffs) if c]
            weight = len(support)
            assert weight == record["weight"] and 0 < weight <= 19
            assert sum(i for i, _ in support) % p == 0 and not remainder(coeffs, defining)
            reciprocal = any(all(c == PRODUCT[s][CONJ[coeffs[-i % p]]] for i, c in support)
                             for s in (1, 2, 3))
            assert int(reciprocal) == record["reciprocal"]
            orbit = images(support, p, squares)
            assert (a, b) == min(orbit) and (a, b) not in keys
            assert record["size"] == p * len(orbit)
            keys.add((a, b))
            orbits[weight, reciprocal] += 1
            populations[weight, reciprocal] += record["size"]
        elif fields[0] == "summary":
            row = {k: int(v) for k, v in (t.split("=") for t in fields[1:])}
            key = (row["weight"], bool(row["reciprocal"]))
            assert key not in summary
            summary[key] = row["orbits"], row["words"]
        else:
            expected = {53: 726344685, 59: 1640706321}[p]
            assert fields[:5] == [f"p={p}", f"k={(p+1)//2}", "radius=7", f"leaves={expected}",
                                  f"distance={WITNESSES[p][0]}"]
            assert not radius_replayed
            radius_replayed = True
    assert radius_replayed and summary == {k: (orbits[k], populations[k]) for k in orbits}
    if p == 53:
        assert {w: n for (w, reciprocal), n in populations.items() if not reciprocal} == masses()
        assert not any(reciprocal for w, reciprocal in populations)
    else:
        assert [orbits[w, True] for w in range(14, 20)] == [1, 1, 1, 2, 12, 6]
        assert [orbits[w, False] for w in range(14, 20)] == [0, 3, 5, 26, 76, 433]
        assert len(keys) == 566
        # Independently link the minimum orbit with the completed mod-eight packet.
        positive = {1: 1, 6: 3, 10: 1, 16: 2, 19: 2, 24: 2, 29: 2}
        support = list(positive.items()) + [(p-i, CONJ[c]) for i, c in positive.items()]
        assert min(images(support, p, squares)) in keys
    print(f"verified {len(keys)} canonical orbits over one primitive factor at {p}")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for p in (53, 59):
        args.add_argument(f"--catalog{p}", type=argparse.FileType("r"))
    options = args.parse_args()
    check_witnesses()
    print("verified four nonzero witnesses by GF(4) polynomial division")
    print("published shortened-distribution check at 53", sorted(masses().items()))
    for prime in (53, 59):
        catalog = getattr(options, f"catalog{prime}")
        if catalog:
            verify_catalog(catalog, prime)
