"""Check the explicit D12a bordering, automorphism order, and short-word neighbor tests.

Run with Python 3.9+ in any directory. --basis accepts 30 decimal masks from
binary60.py --basis. By default compute the input basis from reciprocal59-code.py.
--permutation prints the original coordinate used at each named-border coordinate.
The two short-word censuses are derived solely from the named binary matrices.
"""
from argparse import ArgumentParser
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

_spec = spec_from_file_location("binary60", Path(__file__).resolve().with_name("binary60.py"))
binary60 = module_from_spec(_spec)
_spec.loader.exec_module(binary60)

N = 29
ONES = (1 << N) - 1
D12A = 0x2DD1D3


def check(predicate, message):
    if not predicate:
        raise ArithmeticError(message)


def weight(x):
    return bin(x).count("1")


def span(words):
    rows = {}
    for word in words:
        while word:
            pivot = word.bit_length()
            if pivot not in rows:
                rows[pivot] = word
                break
            word ^= rows[pivot]
    return rows


def rotate(row, step):
    return ((row << step) & ONES) | (row >> (N - step))


def permute(word, columns):
    return sum(((word >> old) & 1) << j for j, old in enumerate(columns))


def permutation():
    """Order (A,B,p,q) for the named D12a bordered presentation."""
    result = [None] * 58 + [58, 59]
    for i in range(N):
        s = pow(4, i, 59)
        j = min(s, 59 - s) - 1
        a, b = (j, j + 29) if s < 30 else (j + 29, j)
        result[(20*i) % 29] = a
        result[29 + (20*i + 8) % 29] = b
    check(sorted(result) == list(range(60)), "60-way coordinate permutation")
    return result


def reciprocal_basis():
    centered = binary60.CENTERED
    checks = centered.dual_rows(centered.source().col_table())
    rows = span(checks)
    generators = []
    for i in range(59):
        if i + 1 in rows:
            continue
        word = 1 << i
        for k, row in sorted(rows.items()):
            if weight(word & row) % 2:
                word ^= 1 << (k - 1)
        check(all(weight(word & r) % 2 == 0 for r in checks), "null vector")
        generators.append(binary60.image(word))
    return generators


def transpose(matrix):
    n = len(matrix)
    return [sum(((row >> j) & 1) << i for i, row in enumerate(matrix)) for j in range(n)]


def systematic_words(matrix):
    n = len(matrix)
    return [(1 << j) | (row << n) for j, row in enumerate(matrix)]


def short_words(matrix):
    """Return every nonzero graph word of weight at most 10 for an orthogonal matrix."""
    n = len(matrix)
    check(all(weight(row & col) % 2 == (i == j)
              for i, row in enumerate(matrix) for j, col in enumerate(matrix)), "orthogonal matrix")
    out = set()
    for flip, rows in enumerate((matrix, transpose(matrix))):
        for k in range(1, 6):
            for sites in combinations(range(n), k):
                u = v = 0
                for j in sites:
                    u |= 1 << j
                    v ^= rows[j]
                if weight(v) + k <= 10:
                    out.add((v | (u << n)) if flip else (u | (v << n)))
    return out


def stabilizer_check(minima):
    """Equitable refinement of the minimum-word incidence graph with vertex 0 fixed."""
    edges = [[] for _ in range(60 + len(minima))]
    for i, word in enumerate(sorted(minima), 60):
        for j in range(60):
            if (word >> j) & 1:
                edges[i].append(j)
                edges[j].append(i)
    degrees = Counter(map(len, edges[:60]))
    check(degrees == {9: 58, 29: 2}, "coordinate orbits by degree")
    colors = [2] + [0]*59 + [1]*len(minima)
    sizes = [len(set(colors))]
    while True:
        signatures = [(color, tuple(sorted(colors[j] for j in adj)))
                      for color, adj in zip(colors, edges)]
        keys = {value: i for i, value in enumerate(sorted(set(signatures)))}
        colors = [keys[v] for v in signatures]
        if len(keys) == sizes[-1]:
            break
        sizes.append(len(keys))
    check(sizes[-1] == len(edges) == 118, "ordinary coordinate stabilizer is trivial")
    return sizes


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--basis", type=Path)
    parser.add_argument("--permutation", action="store_true")
    args = parser.parse_args()
    source = (list(map(int, args.basis.read_text().split())) if args.basis else reciprocal_basis())
    named_order = permutation()
    original = [permute(v, named_order) for v in source]
    pure = [rotate(D12A, j) for j in range(N)]
    # For the 30-by-30 bordered matrix the two systematic sides are (q,A) and (p,B).
    border = [ONES << 1] + [1 | ((row ^ ONES) << 1) for row in pure]
    systematic_order = [59, *range(29), 58, *range(29, 58)]
    named_rows = systematic_words(border)
    mapped = [permute(word, systematic_order) for word in original]
    check(len(span(mapped)) == len(span(named_rows)) == len(span(mapped + named_rows)) == 30,
          "equality of the two full 60-coordinate codes")
    if args.permutation:
        print("source indices for (A,B,p,q)", *named_order)
    print("bordered generator equality verified, pure first row", hex(D12A))

    minimum58 = short_words(pure)
    check(Counter(map(weight, minimum58)) == {10: 203} and len(span(minimum58)) == 29,
          "D12a minimum and its span")
    check(all(weight(w & ONES) % 2 for w in minimum58), "unique safe functional")
    minimum60 = short_words(border)
    check(Counter(map(weight, minimum60)) == {10: 58} and len(span(minimum60)) == 30,
          "60-point minimum and its span")
    # Undo the coordinate reorder to make the centers the final pair.
    back = [systematic_order.index(i) for i in range(60)]
    minima = {permute(w, back) for w in minimum60}
    check(all(weight(w >> 58) == 1 for w in minima), "unequal tail on every minimum")
    print("weights through 10 and their spans: D12a (203,29), border (58,30)")
    sizes = stabilizer_check(minima)

    shift = [(i + 1) % N for i in range(N)] + [N + (i + 1) % N for i in range(N)] + [58, 59]
    reflect = [N + (-i) % N for i in range(N)] + [(-i) % N for i in range(N)] + [59, 58]
    for action in (shift, reflect):
        images = [permute(w, action) for w in original]
        check(len(span(original + images)) == 30, "dihedral generators preserve the code")
    print("refinement class counts", sizes, "coordinate automorphism group order 58")

    d13 = [ONES << 1] + [1 | (rotate(0x3ef6b77, j) << 1) for j in range(N)]
    witness = 0xe084a4440000003
    check(not short_words(d13) and weight(witness) == 12 and
          witness == systematic_words(d13)[0] ^ systematic_words(d13)[1],
          "published D13 distance-12 control")
    check(len(span(named_rows + systematic_words(d13))) == 58, "intersection with D13")
    print("D13 minimum 12, common dimension 2, labeled distance 28")


if __name__ == "__main__":
    main()
