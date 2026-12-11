"""Reconstruct the deepest affine-color cases using a split powerset join."""

from collections import defaultdict
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
CHECK = runpy.run_path(str(HERE / "binary-unitary-order-four53-control.py"))
P = 53
FULL = (1 << P) - 1
TARGET = [34, 36, 36]
# U, slope, first mask, its image, and counts through the first failing lag.
CASES = (
    (796115423306754, 23, 281758632812986, 53687338869316,
     [1048576, 138876, 73104, 7558, 986, 140, 20, 6, 2, 2, 0]),
    (796115423306754, 30, 2411438849835776, 6580882908413984,
     [1048576, 138816, 73104, 7558, 986, 140, 20, 6, 2, 2, 0]),
    (97001837431075, 49, 7356282852395922, 2181573913281368,
     [262144, 34710, 18242, 2262, 279, 19, 5, 0]),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def convolve(u, mask):
    # Count ordered summands at each position independently of the half tables.
    sites = [j for j in range(P) if u & (1 << j)]
    return sum((sum((mask >> ((i-j) % P)) & 1 for j in sites) % 2) << i for i in range(P))


def check(u, slope, a, b, expected):
    require(b == convolve(u, a) ==
            sum(1 << (slope*i % P) for i in range(P) if a & (1 << i)), "affine case")
    free = [i for i in range(P) if not a & (1 << i)]
    free_split = len(free) // 2
    left = defaultdict(list)
    for f, g in CHECK["halves"](free[:free_split], u):
        left[g & b].append((f, g))

    size = 35 - a.bit_count()
    counts = [0] * len(expected)
    finalists = []
    for f2, g2 in CHECK["halves"](free[free_split:], u):
        for f1, g1 in left.get(g2 & b, ()):
            counts[0] += 1
            f, g = f1 | f2, g1 ^ g2
            if f.bit_count() != size:
                continue
            counts[1] += 1
            if g.bit_count() != size:
                continue
            counts[2] += 1
            x, y = (a, f, FULL ^ a ^ f), (b, g, FULL ^ b ^ g)
            for lag in range(1, len(expected)-2):
                m, n = CHECK["lag"](x, lag)
                r, t = CHECK["lag"](y, lag)
                histogram = [m+r, n+t, 106-m-r-n-t]
                if lag == len(expected)-3:
                    literal = CHECK["LITERAL"](x, y)
                    require(literal[:lag] == [TARGET] * (lag-1) + [histogram],
                            "literal directed differences")
                    require(f & a == g & b == 0 and g == convolve(u, f), "finalist colors")
                    finalists.append((f, g, histogram))
                if histogram != TARGET:
                    break
                counts[2+lag] += 1
    require(counts == expected and len(finalists) == expected[-2], "case coverage")
    print(f"U={u} slope={slope} A={a} B={b} counts={counts}")
    for f, g, histogram in sorted(finalists):
        print(f"  F={f} G={g} lag {len(expected)-3} {histogram}")
    return finalists


def reverse(mask):
    return sum(1 << (-i % P) for i in range(P) if mask & (1 << i))


if __name__ == "__main__":
    results = [check(*case) for case in CASES]
    for finalists in results[:2]:
        require(sorted(h for f, g, h in finalists) == [[32, 34, 40], [32, 40, 34]],
                "lag-eight histograms")
    a, b = CASES[0][2:4]
    require((reverse(b), reverse(a)) == CASES[1][2:4], "reverse-swap affine masks")
    first = {(f, g) for f, g, _ in results[0]}
    second = {(f, g) for f, g, _ in results[1]}
    require({(FULL ^ a ^ f, FULL ^ b ^ g) for f, g in first} == first and
            {(reverse(g), reverse(f)) for f, g in first} == second,
            "a single orbit for the four finalists")
