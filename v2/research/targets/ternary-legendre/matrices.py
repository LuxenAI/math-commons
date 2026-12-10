"""Build and verify the two Butson matrices, representing entries by sixth-root exponents."""
from itertools import combinations
import json
from pathlib import Path

DATA = (Path(__file__).resolve().parents[3] /
        "runs/ternary-legendre-119-275/20261210-010912-c549/work/cert/pairs.json")
POWERS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
popcount = getattr(int, "bit_count", lambda x: bin(x).count("1"))


def matrix(a, b):
    """Each integer e represents exp(2*pi*i*e/6)."""
    n = len(a)
    one, minus = [0]*n, [3]*n
    rows = [[0, 0] + one + one, [0, 3] + one + minus]
    for i in range(n):
        rows.append([0, 0] + [2*int(w[(j-i) % n]) for w in (a, b) for j in range(n)])
    for i in range(n):
        adjoint_b = [(-2*int(b[(i-j) % n])) % 6 for j in range(n)]
        negative_adjoint_a = [(3-2*int(a[(i-j) % n])) % 6 for j in range(n)]
        rows.append([0, 3] + adjoint_b + negative_adjoint_a)
    return rows


def check(rows, order):
    if len(rows) != order:
        raise ValueError("row count")
    masks = []
    for row in rows:
        if len(row) != order or any(e not in range(6) for e in row):
            raise ValueError("row length or alphabet")
        masks.append([sum(1 << j for j, e in enumerate(row) if e == a) for a in range(6)])
    for i, j in combinations(range(order), 2):
        x = y = 0
        for a, left in enumerate(masks[i]):
            for b, right in enumerate(masks[j]):
                count = popcount(left & right)
                u, v = POWERS[(a-b) % 6]
                x += count*u
                y += count*v
        if (x, y) != (0, 0):
            raise ValueError(f"nonorthogonal rows {i}, {j}")
    print(f"Order {order}: all {order*(order-1)//2} row pairs orthogonal over the sixth roots")


if __name__ == "__main__":
    pairs = json.loads(DATA.read_text())
    for n in (119, 275):
        check(matrix(*pairs[str(n)]), 2*n+2)
