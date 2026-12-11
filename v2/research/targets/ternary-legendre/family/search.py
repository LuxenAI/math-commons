"""Classify separate cyclic order-20 multipliers at length 275. Python 3.8+."""
from collections import defaultdict
from math import gcd
from pathlib import Path
from runpy import run_path

cert = run_path(str(Path(__file__).with_name("check.py")))
N, U = cert["N"], cert["MULTIPLIER"]


def cycles(unit):
    seen = set()
    for start in range(N):
        if start in seen:
            continue
        index = start
        orbit = []
        while index not in seen:
            orbit.append(index)
            seen.add(index)
            index = index * unit % N
        yield orbit


def edge_weights(orbits):
    """Each digit records one phase difference at one representative lag."""
    index, sign = {}, {}
    for i, orbit in enumerate(orbits):
        for k, j in enumerate(orbit):
            index[j], sign[j] = i, (-1)**k

    # Each edge is charged to its later orbit, once both colors are known.
    weights = defaultdict(int)
    target = 0
    for t, orbit in enumerate(orbits[1:]):
        lag = orbit[0]
        unit = [1024**(3*t + d) for d in range(3)]
        target += 182*unit[0] + 184*(unit[1] + unit[2])
        for j in range(N):
            k = (j + lag) % N
            p, q = index[j], index[k]
            for a in range(3):
                for b in range(3):
                    if p == q and a != b:
                        continue
                    digit = unit[(a*sign[j] - b*sign[k]) % 3]
                    if p >= q:
                        weights[p, a, q, b] += digit
                    else:
                        weights[q, b, p, a] += digit
    # Prepack the lookup for each orbit and current color.
    tables = [[[tuple(weights[p, a, q, b] for b in range(3)) for q in range(p+1)]
               for a in range(3)] for p in range(len(orbits))]
    return tables, target


def profiles(orbits, real_profiles):
    tables, target = edge_weights(orbits)
    labels = [0] * len(orbits)
    first = {}
    others = defaultdict(list)

    def visit(i, zeros, code, score):
        if i == len(orbits):
            if score in first:
                others[score].append(code)
            else:
                first[score] = code
            return
        size = len(orbits[i])
        if size in (1, 5, 10):
            options = (0,)
        elif size == 4 or zeros == 0:
            options = (1, 2)
        elif len(orbits) - i == zeros:
            options = (0,)
        else:
            options = (0, 1, 2)
        for color in options:
            labels[i] = color
            add = sum(row[labels[j]] for j, row in enumerate(tables[i][color]))
            visit(i+1, zeros - int(size == 20 and color == 0), 3*code + color, score+add)

    visit(0, 4, 0, 0)
    tested = len(first) + sum(map(len, others.values()))
    if tested != 732160:
        raise ValueError(f"incomplete traversal, visited {tested} candidates")

    def unpack(code):
        word = [None] * N
        for orbit in reversed(orbits):
            code, color = divmod(code, 3)
            for j in orbit:
                word[j] = color
                color = -color % 3
        return tuple(word)

    # At lag j, retrieve the triple at its orbit representative and
    # interchange the last two coordinates on odd steps.
    representative = {}
    for i, orbit in enumerate(orbits[1:]):
        for k, j in enumerate(orbit):
            representative[j] = (30*i, k % 2)

    pure = next(u for u in range(26, N, 25) if pow(u, 5, N) == 1)
    tests = [(30*i, *representative[orbit[0] * pure % N])
             for i, orbit in enumerate(orbits[1:])]
    tests = [(i, j, flip) for i, j, flip in tests if i != j or flip]
    mask = (1 << 30) - 1
    low_digits = sum(1023 << (30*i) for i in range(len(orbits) - 1))

    def triple(score, offset, flip):
        value = (score >> offset) & mask
        if not flip:
            return value
        d0 = value & 1023
        d1 = (value >> 10) & 1023
        d2 = value >> 20
        return d0 + (d2 << 10) + (d1 << 20)

    for score, code in first.items():
        # A different order-five part would force pure mod-11 invariance.
        if all(((score >> i) & mask) == triple(score, j, flip) for i, j, flip in tests):
            raise ValueError("unresolved pure mod-11 invariance")
        # A different 2-part with the same 5-part forces real correlations.
        # For real profiles the match count determines the whole triple.
        if ((score >> 10) ^ (score >> 20)) & low_digits == 0:
            matches = tuple((score >> representative[j][0]) & 1023 for j in range(1, N))
            real_profiles.add(matches)
        other = target - score
        if other in first:
            for x in [code] + others[score]:
                for y in [first[other]] + others[other]:
                    yield unpack(x), unpack(y)


def generators():
    """One generator per cyclic subgroup of order 20."""
    groups = set()
    for unit in range(1, N):
        if gcd(unit, N) != 1:
            continue
        group = frozenset(pow(unit, k, N) for k in range(20))
        if len(group) == 20 and group not in groups:
            groups.add(group)
            yield unit


def order(unit, modulus):
    return next(i for i in range(1, 21) if pow(unit, i, modulus) == 1)


def run(unit, real_profiles):
    shape = order(unit, 25), order(unit, 11)
    if shape[0] == 4 or shape[1] <= 2:
        print(unit, shape, "handled by the subgroup arguments", flush=True)
        return set()
    orbits = sorted(cycles(unit), key=len)
    short = [1, 4, 10] if shape[1] == 10 else [1, 4, 5, 5]
    if list(map(len, orbits)) != short + [20] * 13:
        raise ValueError("unexpected multiplier action")
    actual = set(profiles(orbits, real_profiles))
    if len(real_profiles) != (370 if shape[1] == 10 else 395):
        raise ValueError("unexpected real profile count")
    for a, b in actual:
        for x in (a, b):
            if any((x[j] + x[unit*j % N]) % 3 for j in range(N)):
                raise ValueError("inconsistent multiplier")
    print(unit, shape, "732160 words tested,", len(actual), "ordered pairs", flush=True)
    return actual


def main():
    units = list(generators())
    if len(units) != 12:
        raise ValueError("unexpected subgroup count")
    real = {u: set() for u in units}
    solutions = {u: run(u, real[u]) for u in units}
    for u, profiles_u in real.items():
        for row in profiles_u:
            complement = tuple(182 - x for x in row)
            if any(complement in real[v] for v in units if v != u):
                raise ValueError("cross-group real solution")
    print("No distinct groups give compatible profiles.")
    word = cert["expand"](cert["SEEDS"])
    transforms = {tuple(sign * word[u*j % N] % 3 for j in range(N))
                  for u in range(1, N) if gcd(u, N) == 1 for sign in (1, -1)}
    expected = set()
    for a in transforms:
        cert["check"](a)
        expected.add((a, tuple(-x % 3 for x in a)))
        expected.add((a, tuple(a[-j % N] for j in range(N))))
    if solutions[U] != expected or len(expected) != 40 or len(transforms) != 20:
        raise ValueError("classification mismatch")
    if any(solutions[u] for u in units if u != U):
        raise ValueError("unexpected additional solution group")
    print("Generators with solutions:", [u for u in units if solutions[u]])
    print("Total distinct ordered pairs:", len(set().union(*solutions.values())))


if __name__ == "__main__":
    main()
