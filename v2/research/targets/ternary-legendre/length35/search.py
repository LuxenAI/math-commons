"""Recreate the restricted search using Python 3.8+ and no packages.

Count labeled words with a fixed zero line, invariance under 6, normalized
contents (11,12,12), and a partner obtained by reading every eighth symbol.
No claim of exhaustive coverage outside this family.
"""
from itertools import combinations
from math import gcd
from pathlib import Path
from runpy import run_path

verifier = run_path(str(Path(__file__).with_name("verify.py")))
A, check_pair = verifier["A"], verifier["check_pair"]
popcount = getattr(int, "bit_count", lambda x: bin(x).count("1"))

N = 35
FULL = (1 << N) - 1
FIXED = sum(1 << j for j in range(0, N, 7))
ORBITS = [(1 << j) | (1 << (6*j % N)) for j in range(N) if j < 6*j % N]


def profile(masks, shift):
    rotated = [((x >> shift) | (x << (N - shift))) & FULL for x in masks]
    same = sum(popcount(x & y) for x, y in zip(masks, rotated))
    one = sum(popcount(masks[(i+1) % 3] & rotated[i]) for i in range(3))
    return same, one


def run():
    if len(ORBITS) != 15 or FIXED + sum(ORBITS) != FULL:
        raise RuntimeError("orbit partition failed")
    tested, hits = 0, []
    for zeros in combinations(ORBITS, 3):
        z = FIXED | sum(zeros)
        rest = [o for o in ORBITS if not (o & z)]
        for ones in combinations(rest, 6):
            one = sum(ones)
            colors = [z, one, FULL ^ z ^ one]
            tested += 1
            # Reject on the first bad shift. The third count follows from 70.
            for s in range(1, 35):
                a, b = profile(colors, s)
                c, d = profile(colors, 8*s % N)
                if a+c != 22 or b+d != 24:
                    break
            else:
                word = "".join(str(next(i for i, x in enumerate(colors) if x >> j & 1))
                               for j in range(N))
                check_pair(word, "".join(word[8*j % N] for j in range(N)))
                hits.append(word)
    print(f"{tested} labeled words tested, {len(hits)} successful, supplied word found: {A in hits}")
    # Translate along the zero line, decimate by a unit and optionally conjugate.
    orbit = {"".join(str((sign * int(A[(u*j + shift) % N])) % 3) for j in range(N))
             for sign in (1, -1) for shift in range(0, N, 7)
             for u in range(1, N) if gcd(u, N) == 1}
    print(f"Supplied word has {len(orbit)} transforms, equal to all hits: {set(hits) == orbit}")
    if tested != 420420 or len(hits) != 120 or set(hits) != orbit:
        raise RuntimeError("failed search replay")


if __name__ == "__main__":
    run()
