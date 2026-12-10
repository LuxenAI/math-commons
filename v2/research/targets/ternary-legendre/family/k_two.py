"""Exact moment test for an unchanged prime-power assignment at 11 or 13."""
from itertools import combinations


def candidates(r):
    # Multiply the fold by a sign to make its sum +2.
    # With the nonexceptional sign factored out, the entries are powers
    # of omega except for at most one -2 times a power of omega.
    sign = 1 if r == 11 else -1
    limit = (4 + 17*(r-1))//r
    for exception in (None, 0, 1, 2):
        n = r - int(exception is not None)
        if n + 4*(r-n) > limit:
            continue
        for a in range(n+1):
            for b in range(n-a+1):
                counts = [a, b, n-a-b]
                totals = counts.copy()
                if exception is not None:
                    totals[exception] -= 2
                if totals[0]-totals[2] != 2*sign or totals[1] != totals[2]:
                    continue
                # Translate an exceptional coefficient or any specified
                # occurrence of a least frequent symbol to position 0.
                if exception is None:
                    first = min((counts[i], i) for i in range(3) if counts[i])[1]
                    counts[first] -= 1
                else:
                    first = exception
                for ones in combinations(range(1, r), counts[1]):
                    remaining = [x for x in range(1, r) if x not in ones]
                    for twos in combinations(remaining, counts[2]):
                        phase = [first]+[0]*(r-1)
                        for x in ones:
                            phase[x] = 1
                        for x in twos:
                            phase[x] = 2
                        yield tuple(phase), exception is not None


def canonical(phase):
    r = len(phase)
    return all(phase <= tuple(phase[(i*u) % r] for i in range(r))
               for u in range(2, r))


def correlation(phase, exceptional):
    r = len(phase)
    result = []
    for t in range(r):
        counts = [0, 0, 0]
        for i, a in enumerate(phase):
            j = (i+t) % r
            scale = (-2)**(int(i == 0)+int(j == 0)) if exceptional else 1
            counts[(a-phase[j]) % 3] += scale
        a, b, c = counts
        result.append((a-c, b-c))
    return result


def square(v):
    """Cyclic convolution in the basis 1, omega."""
    r = len(v)
    out = []
    for t in range(r):
        x = y = 0
        for j, (a, b) in enumerate(v):
            c, d = v[(t-j) % r]
            x += a*c-b*d
            y += a*d+b*c-b*d
        out.append((x, y))
    return out


def check(r):
    total = reduced = 0
    for phase, exceptional in candidates(r):
        total += 1
        if not canonical(phase):
            continue
        reduced += 1
        v = correlation(phase, exceptional)
        for _ in range(4):
            v = square(v)
        x, y = v[0]
        if y != 0 or x*10**16 <= 171**16:
            raise ValueError(f"moment does not rule out {r}, {phase}, {exceptional}")
    return total, reduced


if __name__ == "__main__":
    for r, expected in ((11, (10080, 1016)), (13, (79002, 6602))):
        actual = check(r)
        if actual != expected:
            raise ValueError(f"coverage mismatch at {r}: {actual} != {expected}")
        print(r, actual)
