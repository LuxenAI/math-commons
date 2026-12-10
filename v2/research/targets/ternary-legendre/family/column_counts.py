"""Dimension-independent weight bases and short-column count checks. Python 3.8+."""

from fractions import Fraction as Q
from itertools import combinations, product

def det(A):
    if len(A) == 1:
        return A[0][0]
    return sum((-1)**j * c * det([r[:j]+r[j+1:] for r in A[1:]])
               for j, c in enumerate(A[0]) if c)

def weight_patterns():
    V = [(1, 0), (0, 1), (-1, -1)]
    rows = [a+b+(1,) for a in V for b in V]
    rows += [r+(c,) for a in V for r in (a+(0, 0), (0, 0)+a)
             for c in (-1, 0, 1)]
    patterns = set()
    for A in combinations(rows, 4):
        d = det([r[:4] for r in A])
        if not d:
            continue
        x, y, z, w = [Q(det([r[:j]+r[4:]+r[j+1:4] for r in A]), d)
                      for j in range(4)]
        a, b = (x, y, -x-y), (z, w, -z-w)
        for row in A:
            left, right, c = any(row[:2]), any(row[2:4]), row[4]
            if left and right:
                continue
            partner = -1 if c == -1 else 1-c
            if partner not in (b if left else a):
                break
        else:
            patterns.add(tuple(sorted((tuple(sorted(a)), tuple(sorted(b))))))
    return patterns


def energy(a, b, c):
    """Minimum |b_i + z|^2 over the three cube roots z for given counts."""
    return a*a + b*b + c*c - a*b - b*c - c*a + 1 - a - b - c + 3*min(a, b, c)


def first_shape(R):
    for n in range(R+1):
        for u in range((R-n)//2+1):
            left = (u, R-n-2*u, u+n)
            for v in range(R-n+1):
                right = (n, v, R-n-v)
                if sum(x % 2 for x in right) > R % 2:
                    continue
                if energy(*left) + energy(*right) < 2*(R+1):
                    yield n, u, v


def second_shape(R):
    # The high frequencies are h and R-h. Order them, then sort each low pair.
    for h in range(R//2+1):
        for x in range((R-h)//2+1):
            for y in range(h//2+1):
                left, right = (h, x, R-h-x), (R-h, y, h-y)
                if energy(*left) + energy(*right) < 2*(R+1):
                    yield h, x, y


def correlation(w, t):
    """Coordinates in the basis 1, omega. Position zero is a dummy."""
    counts = [0, 0, 0]
    for i in range(1, 17):
        j = (i+t) % 17
        if j:
            counts[(w[i]-w[j]) % 3] += 1
    a, b, c = counts
    return a-c, b-c


def edge_pairs():
    positions = range(1, 17)
    for high in combinations(positions, 8):
        # Use a common decimation to give the first word the least high set.
        if high[0] != 1:
            continue
        if any(tuple(sorted(u*x % 17 for x in high)) < high for u in positions):
            continue
        low = [x for x in positions if x not in high]
        for one in combinations(low, 4):
            w = [0 if j in high else 1 if j in one else 2 for j in range(17)]
            choices = []
            for j in range(1, 9):
                a, b = w[j], w[17-j]
                if a == b:
                    choices.append([(1, 1), (2, 2)] if not a else [(0, 0)])
                elif a*b:
                    break  # unequal pair with no high symbol
                else:
                    mixed = ((0, 1), (1, 0), (0, 2), (2, 0))
                    choices.append([(u, v) for u, v in mixed if (a-b+u-v) % 3 == 0])
            else:
                want = [(-a, -b) for a, b in (correlation(w, t) for t in range(1, 9))]
                for z in product(*choices):
                    if sum((a == 1)+(b == 1) for a, b in z) != 4:
                        continue
                    y = [0]*17
                    for i, (a, b) in enumerate(z, 1):
                        y[i], y[-i] = a, b
                    if all(correlation(y, t) == want[t-1] for t in range(1, 9)):
                        yield tuple(w[1:]), tuple(y[1:])


def check_edge():
    # The first high set is the quadratic residues. Either orientation works
    # independently on the other cycle of the first factor and the first
    # cycle of the second factor.
    def factor(start, low):
        a = [0]*17
        for j in range(8):
            a[start*pow(2, j, 17) % 17] = low if j%2 == 0 else 3-low
        return tuple(a[1:])
    expected = {(factor(3, i), factor(1, j)) for i, j in product((1, 2), repeat=2)}
    if set(edge_pairs()) != expected:
        raise ValueError("unexpected q=17 canonical pairs")
    for words in expected:
        for word in words:
            if any(correlation((0,)+word, t) != (0, 0) for t in range(1, 9)):
                raise ValueError("nonzero sidelobe at q=17")
    print("Four pairs after fixing the first high set, each individually perfect.")


def check():
    half = Q(1, 2)
    expected = {
        ((-3, 0, 3), (-2, 1, 1)),
        ((-1, -1, 2), (-1, -1, 2)),
        ((-2, 1, 1), (0, 0, 0)),
        ((-3*half, 0, 3*half), (-half, -half, 1)),
        ((-1, 0, 1), (-1, 0, 1)),
        ((-1, half, half), (-1, half, half)),
    }
    if weight_patterns() != expected:
        raise ValueError("unexpected weight bases")
    edge_eight = {(7, 3, 3), (7, 4, 2), (7, 4, 3)}
    edge_eight |= {(8, x, y) for x, y in product((2, 3, 4), repeat=2) if (x, y) != (2, 2)}
    if set(second_shape(16)) != edge_eight:
        raise ValueError("unexpected q=17 high and low counts")
    for n, u, v in first_shape(16):
        if min(n, u, v, 16-n-v, 16-n-2*u) <= 0:
            raise ValueError("degenerate q=17 first shape")
    small = {}
    for q in range(19, 42):
        if q % 3 == 0:
            continue
        R = q-1
        for n, u, v in first_shape(R):
            if min(n, u, v, R-n-v, R-n-2*u) <= 0:
                raise ValueError(f"missing symbol in first shape at {q}: {n,u,v}")
            if n < 3:
                small.setdefault(q, set()).add((n, u, v))
    if small != {19: {(2, u, 8) for u in (4, 5, 6)},
                 20: {(2, 5, v) for v in range(7, 11)} | {(2, 6, 8), (2, 6, 9)}}:
        raise ValueError(f"unexpected small minority cases {small}")
    second = {q: set(second_shape(q-1)) for q in (19, 20)}
    if second != {19: {(9, 3, 4), (9, 4, 3), (9, 4, 4)},
                  20: {(9, 4, 4), (9, 5, 4)}}:
        raise ValueError(f"unexpected second shape {second}")
    check_edge()
    print("Six weight patterns. All count tests passed for 19 <= q <= 41, 3 not dividing q.")


if __name__ == "__main__":
    check()
