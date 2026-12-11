"""Check the three-position run inequality directly on cyclic ternary words."""
import argparse
import csv
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = HERE.parents[3] / "runs/ternary-legendre-119-275/20261210-010912-c549/work/cert/pairs.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def window(u, v, w, c):
    return (int((u == c) != (v == c)) + int((v == c) != (w == c))
            + int(u == w) + int(u == v != c) + int(v == w != c) - 1)


def exits(word, c, t):
    return sum(v == c and word[(j + t) % len(word)] != c for j, v in enumerate(word))


def row_metrics(word, c, t):
    n = len(word)
    triples = [(u, word[(j+t) % n], word[(j+2*t) % n]) for j, u in enumerate(word)]
    r = exits(word, c, t)
    e1 = sum(u == v for u, v, w in triples)
    e2 = sum(u == w for u, v, w in triples)
    slack = sum(window(u, v, w, c) for u, v, w in triples)
    require(slack == 6*r + 2*e1 + e2 - n - 2*word.count(c), "row identity")
    if slack == 0:
        require(exits(word, c, 2*t) == 2*r, "boundary doubling at equality")
    return r, slack


def check_pair(rows):
    x, y = rows
    n = len(x)
    h = (n+1)//3
    require(n == len(y) == 3*h-1 and all(sorted(w.count(c) for c in range(3)) == [h-1,h,h]
            for w in rows), "invalid composition")
    smallest = {}
    comparisons = exact = 0
    for t in range(1, n):
        counts = [0, 0, 0]
        for w in rows:
            for j, a in enumerate(w):
                counts[(w[(j+t) % n]-a) % 3] += 1
        require(counts == [2*h-2,2*h,2*h], "original shift equation")
        if 2*t % n == 0:
            continue
        xm, ym = [[row_metrics(w, c, t) for c in range(3)] for w in rows]
        for c, (rx, sx) in enumerate(xm):
            for d, (ry, sy) in enumerate(ym):
                a = x.count(c) + y.count(d)
                runs, slack = rx+ry, sx+sy
                require(slack == 6*runs - 2*a - 4 >= 0, "pair identity")
                require(runs >= (a+4)//3 >= (2*(n+1)+8)//9, "integer lower bounds")
                if runs == (a+4)//3 and a not in smallest:
                    smallest[a] = (t, c, d, runs, slack)
                exact += slack == 0
                comparisons += 1
    return comparisons, exact, smallest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census", type=Path, help="optional cyclic-ternary-census-orbits.tsv")
    args = parser.parse_args()
    for u, v, w, c in product(range(3), repeat=4):
        s = window(u,v,w,c)
        crosses_twice = (u==c) == (w==c) and (u==c) != (v==c)
        exterior_triple = u == v == w != c
        exterior_edge = ((u==c and v == w != c) or (w==c and u == v != c))
        require(s >= 0 and (s == 0) == (not (crosses_twice or exterior_triple or exterior_edge)),
                "local characterization")
    for n in range(1, 6):
        for word in product(range(3), repeat=n):
            for t in range(n):
                for c in range(3):
                    row_metrics(word, c, t)
    samples = {"5": ["00121","00121"],
               "8": ["00012221","01021012"],
               "11": ["00011021212","20122101002"]}
    samples.update(json.loads(PAIRS.read_text()))
    for n, pair in samples.items():
        comparisons, exact, examples = check_pair([tuple(map(int, w)) for w in pair])
        print("period", n, "color choices and steps", comparisons,
              "zero slacks", exact, "one rounded equality per size", examples)
    if args.census:
        checked = comparisons = exact = 0
        with args.census.open() as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["family"] != "k-ary-legendre-pairs" or row["k"] != "3":
                    continue
                count, zeros, _ = check_pair(json.loads(row["rows"]))
                checked += 1
                comparisons += count
                exact += zeros
        require(checked > 0, "no ternary Legendre pairs in supplied table")
        print("census pairs", checked, "color choices and steps", comparisons, "zero slacks", exact)


if __name__ == "__main__":
    main()
