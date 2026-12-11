"""Count centered supports, check witnesses, and replay the small Hermitian-unit controls."""
import argparse
from itertools import combinations, product
from math import comb
from pathlib import Path


def check(condition, message):
    if not condition:
        raise ValueError(message)


def subset_sums(p, sites, max_size):
    """Coefficients of prod (1 + t z^j) modulo z^p-1."""
    counts = [[0] * p for _ in range(max_size + 1)]
    counts[0][0] = 1
    for site in sites:
        for size in range(max_size, 0, -1):
            for residue, value in enumerate(counts[size - 1]):
                counts[size][(residue + site) % p] += value
    return counts


def cut_sizes(p, k):
    left = subset_sums(p, [i for i in range(p // 2) if i != 1], k - 1)
    right = subset_sums(p, range(p // 2, p), k - 1)
    sizes = [sum(n * right[k - 1 - cut][(-1 - r) % p]
                 for r, n in enumerate(left[cut])) for cut in range(k)]
    check(p * sum(sizes) == comb(p - 1, k - 1) - 1, "anchored support total")
    return sizes


def is_unit(word):
    # Two-bit polynomial basis 0, 1, w, 1+w. Conjugation exchanges w and 1+w.
    multiply = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
    conjugate = (0, 1, 3, 2)
    p = len(word)
    for lag in range(p):
        coefficient = 0
        for i, digit in enumerate(word):
            coefficient ^= multiply[digit][conjugate[word[(i - lag) % p]]]
        if coefficient != int(lag == 0):
            return False
    return True


def literal_count(p, k):
    total = 0
    for support in combinations(range(p), k):
        word = [0] * p
        word[support[0]] = 1
        for labels in product((1, 2, 3), repeat=k - 1):
            for i, digit in zip(support[1:], labels):
                word[i] = digit
            if is_unit(word):
                total += 3  # undo the phase normalization of the first nonzero site
    return total


def audit_group(root, p, k, require_complete):
    sizes = cut_sizes(p, k)
    cuts = []
    for cut, anchored in enumerate(sizes):
        path = root / f"{p}-{k}-{cut}.txt"
        if not path.exists() and (p, k) == (53, 13) and cut >= 5 and not require_complete:
            continue
        lines = path.read_text(encoding="ascii").splitlines()
        summary = lines[-1].split()
        check(len(summary) == 11 and summary[:4] == ["cut", str(p), str(k), str(cut)],
              f"{path}: cut header")
        count, feasible, orbits, weighted, successes, normalized, words = map(int, summary[4:])
        check(count == anchored and count >= feasible >= orbits >= successes >= 0,
              f"{path}: support counts")
        check(weighted >= orbits and normalized >= successes and words >= 3 * normalized
              and (words == 0) == (successes == 0) == (normalized == 0), f"{path}: unit counts")
        masks = set()
        for line in lines[:-1]:
            tag, period, weight, mask, digits = line.split()
            mask = int(mask)
            check((tag, period, weight) == ("unit", str(p), str(k)) and
                  0 < mask < 1 << p and mask not in masks, f"{path}: witness header")
            masks.add(mask)
            support = [i for i in range(p) if mask >> i & 1]
            check(len(support) == len(digits) == k and set(digits) <= set("012")
                  and 1 in support and sum(support) % p == 0
                  and sum(i < p // 2 and i != 1 for i in support) == cut,
                  f"{path}: witness support")
            word = [0] * p
            for i, digit in zip(support, digits):
                word[i] = 1 + int(digit)
            check(is_unit(word), f"{path}: witness product")
        check(len(masks) == successes, f"{path}: witness count")
        cuts.append((count, words))
    total = sum(row[1] for row in cuts)
    if p < 53:
        check(total == literal_count(p, k), f"{p}/{k}: literal unit total")
    print(f"p={p} k={k}: cuts={len(cuts)}/{k}, anchored={sum(row[0] for row in cuts)}"
          f"/{sum(sizes)}, recorded labeled units={total}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("unit_filters", type=Path)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    for period, weights in [(7, (3, 5)), (11, (5, 7)), (53, (3, 5, 7, 9, 11, 13))]:
        for weight in weights:
            audit_group(args.unit_filters, period, weight, args.require_complete)
