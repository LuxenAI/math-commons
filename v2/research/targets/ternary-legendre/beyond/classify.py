"""Classify the surviving product family, using standard-library Python 3.8+."""
from itertools import combinations, product
from pathlib import Path
from runpy import run_path

verifier = run_path(str(Path(__file__).with_name("check.py")))
correlations = verifier["correlations"]
require = verifier["require"]
popcount = getattr(int, "bit_count", lambda mask: bin(mask).count("1"))


def row_pairs():
    """Alpha has one zero digit, three ones and three twos."""
    profiles = {}
    for center in range(7):
        rest = [j for j in range(7) if j != center]
        for ones in combinations(rest, 3):
            word = "".join("0" if j == center else "1" if j in ones else "2"
                           for j in range(7))
            profiles[word] = [correlations(word, s) for s in range(1, 4)]
    require(len(profiles) == 140, "row count")
    return {(a, b) for a, b in product(profiles, repeat=2)
            if all(tuple(x+y for x, y in zip(r, s)) == (4, 5, 5)
                   for r, s in zip(profiles[a], profiles[b]))}


def zero_correlation(zero, one, two, t):
    # None of the three masks contains bit 0. Fifteen products survive.
    full = (1 << 17) - 1
    x = ((zero << t) | (zero >> (17-t))) & full
    y = ((one << t) | (one >> (17-t))) & full
    z = ((two << t) | (two >> (17-t))) & full
    same = (x & zero) | (y & one) | (z & two)
    plus = (x & one) | (y & two) | (z & zero)
    return popcount(same) == 5 and popcount(plus) == 5


def column_pairs():
    """Beta has a zero complex value at 0, then eight 0s, four 1s and four 2s."""
    points = [1 << j for j in range(1, 17)]
    perfect = []
    tested = 0
    for ones in combinations(points, 4):
        one = sum(ones)
        rest = [bit for bit in points if not bit & one]
        for twos in combinations(rest, 4):
            tested += 1
            two = sum(twos)
            zero = sum(points) ^ one ^ two
            if all(zero_correlation(zero, one, two, t) for t in range(1, 9)):
                word = "*" + "".join("1" if bit & one else "2" if bit & two else "0"
                                     for bit in points)
                require(all(correlations(word, t) == (5, 5, 5) for t in range(1, 17)),
                        "direct check")
                perfect.append(word)
    require(tested == 900900 and len(perfect) == 4, "column enumeration")

    def complementary(a, b):
        for t in range(1, 17):
            digits = [int(a[-t]), -int(a[t]) % 3, int(b[-t]), -int(b[t]) % 3]
            if sorted(digits) != [0, 0, 1, 2]:
                return False
        return True

    return {(a, b) for a, b in product(perfect, repeat=2) if complementary(a, b)}


def transform(word, unit, shift=0):
    n = len(word)
    return "".join(word[(unit*j + shift) % n] for j in range(n))


def orbit():
    """Common decimation, independent row translations and component exchange."""
    alpha = verifier["ALPHA"]
    beta = verifier["BETA"]
    pairs = set()
    for u, c, d in product(range(1, 7), range(7), range(7)):
        rows = (transform(alpha, u, c), transform(alpha, 3*u, 3*d))
        for v in range(1, 17):
            cols = (transform(beta, v), transform(beta, 3*v))
            pairs.add((rows, cols))
            pairs.add((rows[::-1], cols[::-1]))
    return pairs


if __name__ == "__main__":
    rows, columns = row_pairs(), column_pairs()
    require((len(rows), len(columns)) == (98, 8), "factor counts")
    require(set(product(rows, columns)) == orbit(), "orbit equality")
    print("98 ordered row pairs, 8 ordered column pairs, 784 products in one orbit")
