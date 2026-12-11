"""Exact checks and profile join for single-skew ternary Legendre words."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path

try:
    pop = int.bit_count
except AttributeError:  # Python 3.8
    def pop(value):
        return bin(value).count("1")


def require(test, message):
    if not test:
        raise ValueError(message)


def shift(mask, by, n):
    by %= n
    return ((mask << by) & ((1 << n) - 1)) | (mask >> (n - by))


def masks(positions):
    return sum(1 << i for i in positions)


def profile(n, e, f):
    ring, h = (1 << n) - 1, (n + 1) // 3
    require(not (e & f or (e | f) & ~ring) and min(e, f) >= 0 and
            pop(e) == h - 1 and pop(f) == h, "invalid color classes")
    g = ring ^ e ^ f
    matches, defects = [], []
    for s in range(1, (n + 1) // 2):
        matches.append(sum(pop(x & shift(x, s, n)) for x in (e, f, g)))
        defects.append(pop(f & shift(e, s, n)) - pop(e & shift(f, s, n)))
    return matches, defects


def normalize(n, m, lag):
    return tuple(m[min(s * lag % n, -s * lag % n) - 1] for s in range(1, (n + 1) // 2))


@lru_cache(maxsize=None)
def probes(n):
    # Gaussian test vectors over Z[sqrt(-3)] sampled from two triangular waves.
    def triangle(j):
        j %= n
        return n - 4 * min(j, n-j)
    axes = []
    for k in range(1, (n + 1) // 2):
        a = [7 * triangle(k*j) for j in range(n)]
        b = [4 * triangle(k*j - n//4) for j in range(n)]
        real = [sum(a[j] * a[(j+s) % n] + 3*b[j] * b[(j+s) % n]
                    for j in range(n)) for s in range((n + 1)//2)]
        imag = sum(b[j]*a[(j+1) % n] - a[j]*b[(j+1) % n] for j in range(n))
        constant = n*real[0] + (n-4)*sum(real[1:])
        axes.append((constant, real[1:], 9 * abs(imag)))
    return axes


def rejection(n, amp, normalized):
    for k, (constant, weights, imag) in enumerate(probes(n), 1):
        value = constant - 3*sum(x*y for x, y in zip(weights, normalized)) - amp*imag
        if value < 0:
            return k, value
    return None


def direct_pair(n, left, right):
    def digits(row, desired_sign):
        e, f, t, a = row
        swap = (a > 0) != (desired_sign > 0)
        return [0 if (e >> ((i*t) % n)) & 1 else
                (1 if (f >> ((i*t) % n)) & 1 else 2) ^ (3 if swap else 0)
                for i in range(n)]
    w, v = digits(left, 1), digits(right, -1)
    h = (n + 1) // 3
    for s in range(1, n):
        c = Counter((word[(j+s) % n] - word[j]) % 3 for word in (w, v) for j in range(n))
        require([c[i] for i in range(3)] == [2*(h-1), 2*h, 2*h], "profile join failed")
    return "".join(map(str, w)), "".join(map(str, v))


def catalog(n, files):
    h = (n + 1) // 3
    observed = Counter()
    pool, identities, joins = {}, set(), set()
    for path in files:
        with Path(path).open() as rows:
            for line in rows:
                tag, es, fs, ts, amps = line.split()
                e, f, t, a = map(int, (es, fs, ts, amps))
                require(tag == "word", "invalid output record")
                require((e, f) not in identities, "duplicate catalog record")
                identities.add((e, f))
                m, d = profile(n, e, f)
                nz = [(i+1, z) for i, z in enumerate(d) if z]
                if not nz:
                    require((t, a) == (0, 0), "incorrect zero tag")
                    observed["zero"] += 1
                    continue
                require(nz == [(t, a)] and a % 2 == 0, "incorrect single-skew tag")
                observed["single"] += 1
                observed["absolute amplitudes", abs(a)] += 1
                normalized = normalize(n, m, t)
                if rejection(n, abs(a), normalized):
                    observed["negative test form"] += 1
                    continue
                key = abs(a), normalized
                dual = abs(a), tuple(2*(h-1)-x for x in normalized)
                row = e, f, t, a
                # A self-complementary profile can use the same word twice.
                mate = row if key == dual else pool.get(dual)
                signature = tuple(sorted((key, dual)))
                if mate and signature not in joins:
                    joins.add(signature)
                    print("pair", *direct_pair(n, row, mate))
                pool.setdefault(key, row)
    print("records", len(identities), "counts", dict(observed), "surviving profiles", len(pool),
          "complementary profile orbits", len(joins))


def small(n):
    # Enumerate E modulo all affine maps, then all F avoiding one unused site.
    # Retain duplicates related by an E stabilizer to keep this control simple.
    h, seen, pairs = (n+1)//3, set(), {}
    hist, profiles = Counter(), {}
    for positions in combinations(range(n), h-1):
        e = masks(positions)
        if e in seen:
            continue
        for u in range(1, n):
            v = masks((u*j) % n for j in positions)
            seen.update(shift(v, b, n) for b in range(n))
        remaining = [x for x in range(n) if x not in positions]
        for support in combinations(remaining[1:], h):
            f = masks(support)
            m, d = profile(n, e, f)
            nz = [(i+1, x) for i, x in enumerate(d) if x]
            require(sum(x % 2 for x in d) % 2 == 0, "even parity of odd lags")
            if len(nz) == 1:
                t, a = nz[0]
                hist[abs(a)] += 1
                key = abs(a), normalize(n,m,t)
                row = e, f, t, a
                dual = abs(a), tuple(2*(h-1)-x for x in key[1])
                if dual == key or dual in profiles:
                    pairs[key] = direct_pair(n, row, row if key==dual else profiles[dual])
                profiles[key] = row
    return hist, pairs


def check_cyclotomic():
    orders = {53: (52, 52, 52), 59: (58, 29, 29)}
    for p, expected in orders.items():
        measured = tuple(next(i for i in range(1, p) if pow(q, i, p) == 1) for q in (2, 3, 5))
        require(measured == expected, "wrong splitting degrees")
    rejected = 0
    for i in range(29):
        for j in range(29):
            if i == j:
                continue
            m = [19]*29
            m[i], m[j] = 29, 9
            require(rejection(59, 10, m) is not None, "surviving constant-mod-five pattern")
            rejected += 1
    require(rejected == 812, "incomplete profile traversal")
    print("59: all 812 ordered nonconstant profiles have a negative integer mate form")


def selftest():
    check_cyclotomic()
    for n, count in ((5,0), (11,2), (17,8)):
        hist, pairs = small(n)
        require(hist == ({2:count} if count else {}) and len(pairs) == (1 if n == 11 else 0),
                "small enumeration changed")
        if n == 11:
            for amp, normalized in pairs:
                require(rejection(n, amp, normalized) is None, "rejected an actual mate")
        print("small", n, "single-skew records", count, "complementary profiles", len(pairs))
    for e, f, lag, amplitude in ((4520253034857473,335144947550684,12,2),
                                 (319874132884998,1205075302105256,20,-2)):
        m, d = profile(53,e,f)
        require([(j+1,x) for j,x in enumerate(d) if x] == [(lag,amplitude)],
                "single-skew positive control")
        cert = rejection(53,abs(amplitude),normalize(53,m,lag))
        require(cert is not None, "expected a negative mate form")
        print("53 E",e,"single",lag,amplitude,"negative mate form",cert)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--join", nargs="+", help="complete, non-overlapping word streams")
    parser.add_argument("--period", type=int, choices=(53,59), default=53)
    options = parser.parse_args()
    if options.join:
        catalog(options.period, options.join)
    else:
        selftest()
