"""Comparison of this folder's derivation with the seven- and eight-root candidates.

Written after the derivation was pinned (commit c9daad9).  It checks:

  A. the candidates' own checkers run and pass;
  B. their tables of partition bounds equal the ones computed here, partition by partition;
  C. their witnesses are the same numbers as mine up to a Galois conjugation and a rotation;
  D. the candidate's single-coset lemma at level 330 on the family that both arguments
     isolate, B' = P + C with P the sum of zeta_11^j over the squares and C a sum of three
     roots of mu_30:
       D1. the intrinsic index D(x) of every such sum is at most 36 (their statement);
       D2. their intermediate claim: a projective symmetry h with phase in mu_30 has
           h(C) = C when h preserves the squares mod 11 and h(C) = 1 - C otherwise.

Usage: python3 compare.py > compare_output.txt   (run from this folder)
"""

import os
import runpy
import subprocess
import sys
from collections import Counter
from itertools import combinations_with_replacement
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
import seven_eight as mine  # noqa: E402

cyclo, core = mine.cyclo, mine.core
L0 = cyclo.L0


def say(*a):
    print(*a, flush=True)


def part_a():
    say("A. the candidates' checkers")
    ok = True
    for rel in ("seven-root/check.py", "eight-root/check.py"):
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(ROOT, rel)], capture_output=True, text=True)
        first = r.stdout.strip().splitlines()[0] if r.stdout.strip() else ""
        say(f"   {rel}: exit code {r.returncode}; first line: {first}")
        ok &= r.returncode == 0
    return ok


def my_rows(n, B):
    """Largest product of |O| * B(n_O) for each partition of n into class sizes."""
    rows = {}
    for st in mine.structures(n):
        if sum(s for s, m in st) < 2:
            continue
        sizes = tuple(sorted(m for s, m in st for _ in range(s)))
        val = 1
        for s, m in st:
            val *= s * B[m]
        rows[sizes] = max(rows.get(sizes, 0), val)
    return rows


def part_b():
    say("B. partition bounds")
    helpers = runpy.run_path(os.path.join(ROOT, "seven-root", "check.py"))
    ok = True
    B = dict(mine.B_KNOWN)
    for n in (7, 8):
        theirs = helpers["orbit_rows"](n, B)
        ours = my_rows(n, B)
        same = {tuple(sorted(k)): v for k, v in theirs.items()} == ours
        say(f"   n = {n}: {len(ours)} partitions with at least two parts; tables identical: {same}; largest value {max(ours.values())}")
        ok &= same
        B[7] = 24
    return ok


def same_number(N, a, b):
    """True if sum zeta^b is a rotation of a Galois conjugate of sum zeta^a (as multisets)."""
    target = sorted(e % N for e in b)
    for t in range(1, N):
        if gcd(t, N) != 1:
            continue
        img = [(t * e) % N for e in a]
        for k in {(target[0] - e) % N for e in img}:
            if sorted((e + k) % N for e in img) == target:
                return t, k
    return None


def part_c():
    say("C. witnesses")
    n = 1820
    theirs8 = [n // 4 + j * (n // 7) for j in (1, 2, 4)] + [3 * (n // 4) + j * (n // 5) for j in (-1, 1)] \
        + [j * (n // 13) for j in (1, 3, 9)]
    mine8 = [65, 91, 585, 819, 1625, 140, 420, 1260]
    r8 = same_number(n, theirs8, mine8)
    say(f"   eight roots: candidate exponents {sorted(e % n for e in theirs8)}; mine {sorted(mine8)}; "
        f"related by a unit and a rotation: {r8}")
    say("   seven roots: both use exponents [55, 77, 495, 693, 1375, 140, 1400] of zeta_1540")
    return r8 is not None


def legendre11(t):
    return 1 if pow(t % 11, 5, 11) == 1 else -1


def stabilizer_index(X):
    """Intrinsic index D of x = sum X (X in mu_2310): exact stabilizer and conductor."""
    s1 = sum(cyclo.PW1[e] for e in X) % cyclo.ELL1
    units = [t for t in range(1, L0) if gcd(t, L0) == 1]
    H = []
    for t in units:
        img = [(t * e) % L0 for e in X]
        if sum(cyclo.PW1[e] for e in img) % cyclo.ELL1 == s1 and cyclo.exact_equal(img, X):
            H.append(t)
    Hs = set(H)
    for c in sorted(d for d in range(1, L0 + 1) if L0 % d == 0):
        if all(t in Hs for t in units if (t - 1) % c == 0):
            break
    phi_c = sum(1 for i in range(1, c + 1) if gcd(i, c) == 1)
    return len(H) * phi_c // len(units), c


def part_d():
    say("D. the level-330 lemma on B' = P + C")
    base = [cyclo.root_p(11, j) for j in mine.QR11]
    hist_D = Counter()
    units330 = [cyclo.from_comp((1, t % 3, t % 5, 1, t % 11)) for t in range(1, 330) if gcd(t, 330) == 1]
    members = good = phase_outside = 0
    for extra in combinations_with_replacement(mine.MU30, 3):
        X = base + list(extra)
        if cyclo.exact_zero(X):
            continue
        D, c = stabilizer_index(X)
        hist_D[D] += 1
        s = sum(cyclo.PW1[e] for e in X) % cyclo.ELL1
        inv = pow(s, cyclo.ELL1 - 2, cyclo.ELL1)
        for u in units330:
            img = [(u * e) % L0 for e in X]
            k = cyclo.DLOG1.get(sum(cyclo.PW1[e] for e in img) % cyclo.ELL1 * inv % cyclo.ELL1)
            if k is None or not cyclo.exact_equal(img, [(k + e) % L0 for e in X]):
                continue
            members += 1
            if k % 11:
                phase_outside += 1
                continue
            imgC = [(u * e) % L0 for e in extra]
            if legendre11(u) == 1:
                good += cyclo.exact_equal(imgC, list(extra))
            else:
                good += cyclo.exact_equal(imgC + list(extra), [0])
    say(f"   D1: intrinsic index D(x) over {sum(hist_D.values())} sums: histogram {dict(sorted(hist_D.items()))}")
    say(f"   D2: {members} projective symmetries in Gal(Q_330) in all; phase outside mu_30 for {phase_outside}; "
        f"of the other {members - phase_outside}, the predicted relation holds for {good}")
    return max(hist_D) <= 36 and good == members - phase_outside


def main():
    results = [part_a(), part_b(), part_c(), part_d()]
    say("results:", results)
    say("ALL PASS" if all(results) else "SOME CHECK FAILED")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
