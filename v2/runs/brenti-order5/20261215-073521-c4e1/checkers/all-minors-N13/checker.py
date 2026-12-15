#!/usr/bin/env python3
"""Independent checker for certificate "all-minors-N13" (brenti-order5).

Recomputes, with exact integers, EVERY minor of order m = 2..5 of the truncated
Eulerian triangle T = (E(a,b))_{0<=a,b<=N}, N = 13, classifies each by
admissibility (b_s <= a_s for all s), checks admissible minors are > 0 and
inadmissible minors are == 0, and compares the counts with the data file.

NOTE: this is a finite check (indices <= 13). It is evidence for, not a proof
of, the order-five statement for all indices.
"""
import sys
import json
from itertools import combinations, permutations
from math import comb, factorial

N = 13
MS = (2, 3, 4, 5)


def fail(msg):
    print(json.dumps({"ok": False, "checked": msg}))
    sys.exit(1)


def build_E(n_max):
    E = [[0] * (n_max + 1) for _ in range(n_max + 1)]
    E[0][0] = 1
    for n in range(1, n_max + 1):
        for k in range(0, n_max + 1):
            v = (k + 1) * E[n - 1][k]
            if k >= 1:
                v += (n - k + 1) * E[n - 1][k - 1]
            E[n][k] = v
    return E


def parse(path):
    rows = {}
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) != 4:
                fail("bad data line: %r" % s)
            try:
                m, adm, inadm, fl = (int(p) for p in parts)
            except ValueError:
                fail("non-integer data line: %r" % s)
            if m in rows:
                fail("duplicate m=%d" % m)
            rows[m] = (adm, inadm, fl)
    if sorted(rows) != list(MS):
        fail("data must have exactly m=2..5, got %r" % sorted(rows))
    return rows


def leibniz(M):
    n = len(M)
    tot = 0
    for p in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        prod = 1
        for i in range(n):
            prod *= M[i][p[i]]
        tot += -prod if inv % 2 else prod
    return tot


def main():
    if len(sys.argv) != 2:
        fail("usage: checker.py <data>")
    claimed = parse(sys.argv[1])

    E = build_E(N)
    # Sanity on E: known rows, zero above diagonal, row sums (n+1)!, closed form.
    if E[1][:2] != [1, 1] or E[2][:3] != [1, 4, 1] or E[3][:4] != [1, 11, 11, 1] \
            or E[4][:5] != [1, 26, 66, 26, 1]:
        fail("Eulerian recurrence does not reproduce known rows")
    for n in range(N + 1):
        if any(E[n][k] != 0 for k in range(n + 1, N + 1)):
            fail("E(n,k) != 0 for k>n at n=%d" % n)
        if sum(E[n]) != factorial(n + 1):
            fail("row sum of E at n=%d is not (n+1)!" % n)
        for k in range(n + 1):
            cf = sum((-1) ** j * comb(n + 2, j) * (k + 1 - j) ** (n + 1) for j in range(k + 1))
            if cf != E[n][k]:
                fail("closed form mismatch at E(%d,%d)" % (n, k))

    idx = list(range(N + 1))
    # counts[m] = [adm, inadm, failures]
    counts = {m: [0, 0, 0] for m in MS}
    first_fail = []
    total = 0

    # DFS over row prefixes. For row tuple R (length k), D[cols] = det(E[R[i]][cols[j]]).
    # Extending by row r > R[-1]: det of (k+1)x(k+1) by expansion along last row.
    col_subsets = {k: list(combinations(idx, k)) for k in range(1, 6)}

    def dfs(R, D):
        nonlocal total
        k = len(R)
        if k >= 2:
            m = k
            c = counts[m]
            for cols, d in D.items():
                total += 1
                admissible = all(cols[s] <= R[s] for s in range(m))
                if admissible:
                    c[0] += 1
                    if not d > 0:
                        c[2] += 1
                        if len(first_fail) < 5:
                            first_fail.append((R, cols, d, "adm"))
                else:
                    c[1] += 1
                    if d != 0:
                        c[2] += 1
                        if len(first_fail) < 5:
                            first_fail.append((R, cols, d, "inadm"))
        if k == 5:
            return
        start = R[-1] + 1 if R else 0
        for r in range(start, N + 1):
            row = E[r]
            ND = {}
            for cols in col_subsets[k + 1]:
                if k == 0:
                    ND[cols] = row[cols[0]]
                    continue
                s = 0
                for j in range(k + 1):
                    sub = cols[:j] + cols[j + 1:]
                    term = row[cols[j]] * D[sub]
                    # entry at position (k, j) in (k+1)x(k+1): sign (-1)^(k+j)
                    if (k + j) % 2:
                        s -= term
                    else:
                        s += term
                ND[cols] = s
            dfs(R + (r,), ND)

    dfs((), {})

    # Independent spot-check of the recursive determinants with the Leibniz formula
    # on a deterministic spread of 5x5 minors (and some 3x3/4x4).
    def rec_det(R, C):
        # small helper: recompute via same row-expansion but directly
        return leibniz([[E[a][b] for b in C] for a in R])

    spot = 0
    import random  # deterministic seed; only used to choose sample indices
    rng = random.Random(12345)
    for _ in range(300):
        m = rng.choice(MS)
        R = tuple(sorted(rng.sample(idx, m)))
        C = tuple(sorted(rng.sample(idx, m)))
        d = rec_det(R, C)
        adm = all(C[s] <= R[s] for s in range(m))
        if adm and not d > 0:
            fail("Leibniz spot-check: admissible minor not positive R=%r C=%r" % (R, C))
        if not adm and d != 0:
            fail("Leibniz spot-check: inadmissible minor nonzero R=%r C=%r" % (R, C))
        spot += 1
    # Also check a specific chain of admissible 5x5 minors via Leibniz and DFS consistency
    # implicitly via the counts below.

    for m in MS:
        tot_m = comb(N + 1, m) ** 2
        if sum(counts[m][:2]) != tot_m:
            fail("internal: m=%d enumerated %d minors, expected %d" % (m, sum(counts[m][:2]), tot_m))
        if tuple(counts[m]) != claimed[m]:
            fail("m=%d: recomputed (adm,inadm,failures)=%r but data says %r"
                 % (m, tuple(counts[m]), claimed[m]))
    if first_fail:
        fail("failures found, e.g. %r" % first_fail)
    if any(claimed[m][2] != 0 for m in MS):
        fail("data reports nonzero failures")

    print("counts:", {m: tuple(counts[m]) for m in MS})
    print(json.dumps({
        "ok": True,
        "checked": ("E built from descent recurrence for 0<=n,k<=13 (verified vs known rows, "
                    "zeros above diagonal, row sums (n+1)!, alternating-sum closed form); "
                    "all %d minors of order 2..5 of (E(a,b))_{0<=a,b<=13} recomputed exactly; "
                    "every admissible minor (b_s<=a_s) is >0, every inadmissible minor is 0; "
                    "counts match data for m=2..5; %d Leibniz spot-checks. "
                    "Finite check only (indices<=13), not a proof for all indices."
                    % (total, spot)),
    }))
    sys.exit(0)


if __name__ == "__main__":
    main()
