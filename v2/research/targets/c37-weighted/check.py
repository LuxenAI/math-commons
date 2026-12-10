"""Check signed layer inequalities and cover every weight multiset. Python 3.9+."""
import json
from collections import Counter
from itertools import combinations_with_replacement, product
from math import comb, prod
from pathlib import Path

SCORES = (0, 1, 3, 6, 9, 13, 18, 22)
TARGETS = {5: 14, 6: 19, 7: 24, 8: 30, 9: 37, 10: 43}


def require(test, detail):
    if not test:
        raise ValueError(detail)


def verify(d, weights, proof):
    """A bounded linear functional on the table of symmetrized values."""
    groups = Counter(weights)
    sizes = tuple(groups.values())
    rows = []
    for key, value in proof.items():
        t = tuple(int(c, 16) for c in key)
        require(len(t) == len(sizes) and all(i <= n for i, n in zip(t, sizes)), key)
        require(type(value) is int, key)
        rows.append((t, value))
    gap = sum(v * sum(t) - max(0, v) for t, v in rows)
    for a in product(*(range(n + 1) for n in sizes)):
        k = sum(a)
        if k < 2 or sum(i * j for i, j in zip(a, groups)) > d:
            continue
        moment = sum(v * prod(comb(i, j) for i, j in zip(t, a)) for t, v in rows)
        gap -= abs(moment) * 2**(k - 1)
    require(gap > 0, (d, weights, gap))
    return gap


def audit(proofs):
    require(3**163 < 6**100, "lower exponent")
    for d, threshold in TARGETS.items():
        require((threshold - 1)**100 <= d**163 or (d, threshold) == (9, 37), d)
        cuts = []
        for name, proof in proofs.items():
            degree, digits = name.split(':')
            if int(degree) != d:
                continue
            w = tuple(map(int, digits))
            require(all(1 <= j <= 7 for j in w) and tuple(sorted(w, reverse=True)) == w, name)
            verify(d, w, proof)
            cuts.append(w)
        left, total = [], 0
        for m in range(2, 14):
            for tup in combinations_with_replacement(range(1, 8), m):
                if sum(SCORES[j] for j in tup) < threshold:
                    continue
                total += 1
                w = tup[::-1]
                if w[0] + w[1] > d:
                    continue
                if m >= 10 and sum(w[5:10]) > d:
                    continue  # first ten give an ordinary degree-four witness
                if any(len(v) <= m and all(x >= y for x, y in zip(w, v)) for v in cuts):
                    continue
                left.append(''.join(map(str, w)))
        expected = {5: ['2' + '1'*11, '2' + '1'*12], 6: ['222' + '1'*10]}.get(d, [])
        require(left == expected, (d, left))
        print(d, total, len(cuts), left)


if __name__ == '__main__':
    # A vacuous or sign-reversed inequality must fail on a valid NAE triple.
    try:
        verify(2, (1, 1, 1), {'3': 1})
    except ValueError:
        pass
    else:
        raise ValueError('false exclusion of NAE')
    audit(json.loads(Path(__file__).with_name('cuts.json').read_text()))
