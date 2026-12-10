"""Supply certified integer bounds for the symmetric-word search."""

import math
import subprocess
import sys


# Rotation orbits, assignments, passes at each bound, witness existence.
EXPECTED = {
    5:  (1, 1, 1, 1, True),
    11: (1, 3, 3, 1, False),
    17: (4, 40, 30, 8, True),
    23: (15, 525, 315, 40, False),
    29: (73, 9198, 4410, 291, True),
    41: (1944, 3335904, 1058772, 15227, True),
    47: (10659, 68590665, 17406675, 140462, False),
    53: (60115, 1461395650, 295804080, 1254122, False),
    59: (345345, 31902280410, 5257971004, 11396250, False),
}


def polynomial(t, m):
    """512**m times the degree-m Dirichlet polynomial at t/512."""
    a, b = 2, t
    value = 512 + b
    for _ in range(2, m + 1):
        a, b = b, t*b - 512**2*a
        value = 512*value + b
    return value


def parameters(p):
    if p not in EXPECTED:
        raise ValueError("expected a prime congruent to 5 mod 6 through 59")
    m = (p - 1) // 2
    g = next(g for g in range(2, p)
             if len({min(pow(g, j, p), p - pow(g, j, p)) for j in range(m)}) == m)
    # The degree-m polynomial has m distinct roots, in descending
    # order. Locate each in a disjoint open rounding interval.
    roots = [r for r in range(512, -513, -1)
             if polynomial(2*r-1, m)*polynomial(2*r+1, m) < 0]
    if len(roots) != m:
        raise ValueError("uncertified cosine table")
    c = [512] + roots
    return " ".join(map(str, [p, g] + c + c[:0:-1]))


def verify(p, words):
    h = (p+1)//3
    if len(words) != 2:
        raise ValueError("expected two words")
    for w in words:
        if len(w) != p or [w.count(t) for t in "012"] != [h-1, h, h] or w[1:] != w[:0:-1]:
            raise ValueError("bad length, composition or reflection")
    for s in range(1, p):
        counts = [0, 0, 0]
        for w in words:
            for j in range(p):
                counts[(int(w[j]) - int(w[(j+s) % p])) % 3] += 1
        if counts != [2*h - 2, 2*h, 2*h]:
            raise ValueError(f"failed shift {s}")


def run(binary, p):
    result = subprocess.run([binary], input=parameters(p), text=True, check=True,
                            capture_output=True)
    stats, answer = result.stdout.splitlines()
    length, zeros, orbits, words, first, second = map(int, stats.split())
    m, half = (p-1)//2, (p+1)//6
    if (p != length or zeros != math.comb(m, half-1)
            or words != orbits * math.comb(2*half-1, half-1)
            or not 0 <= second <= first <= words):
        raise ValueError("inconsistent coverage")
    print(f"p={p} zero sets={zeros} orbits={orbits} assignments={words} "
          f"after zero test={first} after all bins={second}", flush=True)
    if answer != "none":
        verify(p, answer.split())
    if (orbits, words, first, second, answer != "none") != EXPECTED[p]:
        raise ValueError(f"changed coverage or witness outcome at length {p}")
    print(answer, flush=True)


if __name__ == "__main__":
    for value in sys.argv[2:] or ("41", "53"):
        run(sys.argv[1], int(value))
