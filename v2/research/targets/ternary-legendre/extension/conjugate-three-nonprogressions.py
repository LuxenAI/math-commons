"""List nonprogression edit inputs and tabulate the local equations at one lag."""
import argparse
from collections import Counter
from itertools import permutations, product
import json


def supports(p):
    charts = {}
    for t in range(2, p):
        images = {(k-i)*pow(j-i, -1, p) % p for i, j, k in permutations((0, 1, t))}
        charts[min(images)] = images
    assert sum(map(len, charts.values())) == p-2
    assert len(charts.pop(2)) == 3  # Progressions.
    assert all(len(images) == 6 for images in charts.values())
    return sorted(charts)


def orientations():
    classes = Counter()
    for x in product(range(3), repeat=3):
        for y in product(range(3), repeat=3):
            if any(i == j for i, j in zip(x, y)) or len(set(x+y)) < 3:
                continue
            if any(abs(x.count(d)-y.count(d)) > 1 for d in range(3)):
                continue
            code = min(tuple(perm[d] for d in u+v) for u, v in ((x,y),(y,x))
                       for perm in permutations(range(3)))
            classes[code] += 1
    assert len(classes) == 7 and set(classes.values()) == {12}
    return sorted(classes)


def exterior_counts(p, code):
    h = (p+1)//3
    x, y = code[:3], code[3:]
    choices = []
    for deficient in range(3):
        outside = tuple(h - (d == deficient) - x.count(d) for d in range(3))
        if min(outside) >= 0 and sorted(outside[d]+y.count(d) for d in range(3)) == [h-1,h,h]:
            choices.append(outside)
    return choices


def local_table(p, t, code, lag):
    edits = (0, 1, t)
    # Keep each directed edge touching an edit once, including edit-to-edit edges.
    starts = sorted(set(edits) | {(i-lag) % p for i in edits})
    edges = [(i, (i+lag) % p) for i in starts]
    neighbors = sorted({j for edge in edges for j in edge} - set(edits))
    h = (p+1)//3
    winding = (0, 1, -1)
    table = {}
    x, y = dict(zip(edits, code[:3])), dict(zip(edits, code[3:]))
    for digits in product(range(3), repeat=len(neighbors)):
        x.update(zip(neighbors, digits))
        y.update(zip(neighbors, digits))
        difference = sum(winding[(x[j]-x[i]) % 3] - winding[(y[j]-y[i]) % 3]
                         for i, j in edges)
        if difference:
            continue
        local = sum((x[j] == x[i]) + (y[j] == y[i]) for i, j in edges)
        assert local % 2 == 0
        table[digits] = (h - 1 - local//2) % 2
    return neighbors, table


def direct_counts(x, lag):
    return Counter((x[(i+lag) % len(x)] - d) % 3 for i, d in enumerate(x))


def control():
    p, t = 11, 3
    assert supports(p) == [t]
    edits = (0, 1, t)
    exterior = sorted(set(range(p)) - set(edits))
    counts = Counter()
    h = (p+1)//3
    for code in orientations():
        exterior_targets = exterior_counts(p, code)
        tables = [local_table(p, t, code, j) for j in range(1, p//2+1)]
        for digits in product(range(3), repeat=len(exterior)):
            x, y = [0]*p, [0]*p
            for i, a, b in zip(edits, code[:3], code[3:]):
                x[i], y[i] = a, b
            for i, d in zip(exterior, digits):
                x[i] = y[i] = d
            balanced = all(sorted(w.count(d) for d in range(3)) == [h-1,h,h] for w in (x,y))
            assert balanced == (tuple(digits.count(d) for d in range(3)) in exterior_targets)
            for j, (neighbors, table) in enumerate(tables, 1):
                a, b = direct_counts(x, j), direct_counts(y, j)
                literal_winding = a[1]-a[2] == b[1]-b[2]
                bit = table.get(tuple(x[i] for i in neighbors))
                assert literal_winding == (bit is not None)
                untouched = sum(x[i] == x[(i+j) % p] for i in exterior if (i+j) % p not in edits)
                passed = bit == untouched % 2
                assert passed == (literal_winding and (a[0]+b[0]-(2*h-2)) % 4 == 0)
                counts["lags"] += 1
                counts["winding"] += literal_winding
                counts["both"] += passed
    assert 0 < counts["both"] < counts["winding"] < counts["lags"] == 7*3**8*5
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", nargs=4, metavar=("P", "T", "EDIT_CODE", "LAG"))
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run with assertions enabled")
    codes = orientations()
    if args.table:
        p, t, raw, lag = args.table
        p, t, lag = map(int, (p, t, lag))
        code = tuple(map(int, raw))
        if p not in (11,53,59) or t not in supports(p) or code not in codes or not 1 <= lag <= p//2:
            parser.error("choose a listed support and edit code, with a positive half-lag")
        neighbors, table = local_table(p, t, code, lag)
        print(json.dumps({"neighbors": neighbors, "exterior_counts": exterior_counts(p, code),
                          "required_parity": {"".join(map(str, a)): b for a, b in table.items()}}))
    else:
        for p in (53,59):
            reps = supports(p)
            print(p, "representatives", reps)
            for code in codes:
                print("".join(map(str, code)), exterior_counts(p, code))
            print(len(reps)*len(codes), "orientations;",
                  len(reps)*sum(len(exterior_counts(p, code)) for code in codes), "with composition")
    if args.control:
        print("period 11", dict(control()))


if __name__ == "__main__":
    main()
