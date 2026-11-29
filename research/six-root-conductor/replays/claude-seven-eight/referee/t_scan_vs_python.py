"""Validate scan.c enumeration and counts against a pure-Python exact enumeration on small cases."""
import subprocess, os
from itertools import combinations_with_replacement
from drive import *
from ref import Cyc

def scanner_hits(N, core, nfree, bound, nparts=3):
    syms = exact_proj_syms(N, core)
    symfile = os.path.join(HERE, "tmp", "sym_test.txt")
    with open(symfile, "w") as f:
        for t, k in syms:
            f.write(f"{t} {k}\n")
    hits = set(); total = 0
    for part in range(nparts):
        cmd = [os.path.join(HERE, "scan"), str(N), str(nfree), str(bound), str(part), str(nparts), symfile] + [str(c) for c in core]
        p = subprocess.run(cmd, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr
        for line in p.stdout.splitlines():
            w = line.split()
            if w[0] == "HIT":
                X = [int(x) for x in w[w.index("exps:") + 1:]]
                r = exact_pg(N, X)
                if r is not None and r[0] > bound:
                    hits.add((tuple(X[:len(core)]), X[len(core)], tuple(sorted(X[len(core) + 1:]))))
            elif w[0] == "DONE":
                total += int([x for x in w if x.startswith("total=")][0][6:])
    return hits, total, syms

def python_hits(N, core, nfree, bound, syms):
    # orbit representatives exactly as in scan.c
    rep = list(range(N))
    def find(a):
        while rep[a] != a:
            a = rep[a]
        return a
    for t, k in syms:
        for e in range(N):
            a, b = find(e), find((t * e - k) % N)
            if a < b: rep[b] = a
            elif b < a: rep[a] = b
    reps = [e for e in range(N) if find(e) == e]
    F = Cyc(N)
    hits = set(); total = 0
    for f0 in reps:
        for rest in combinations_with_replacement(range(N), nfree - 1):
            total += 1
            X = list(core) + [f0] + list(rest)
            r = F.pg_order(X)
            if r is not None and r[0] > bound:
                hits.add((tuple(core), f0, tuple(rest)))
    return hits, total

for N, core, nfree, bound in [(30, [0], 3, 3), (60, [0], 2, 1), (42, [7, 6, 12, 24], 2, 5), (60, [0, 10], 3, 3), (84, [0], 3, 5), (30, [0], 4, 3), (66, [11, 6, 18, 24, 30, 54], 1, 4)]:
    a, ta, syms = scanner_hits(N, core, nfree, bound)
    b, tb = python_hits(N, core, nfree, bound, syms)
    print(N, core, nfree, bound, "scanner:", len(a), ta, "python:", len(b), tb, "EQUAL" if a == b and ta == tb else "MISMATCH", flush=True)

print("--- explain every mismatch: a configuration missed by the scanner must have fewer than 3 projective symmetries of prime order")
def prime_order_count(N, X):
    syms = exact_proj_syms(N, X)
    c = 0
    for t, _ in syms:
        o, x = 1, t
        while x != 1:
            x = x * t % N; o += 1
        if o > 1 and all(o % p for p in range(2, o)):
            c += 1
    return c, len(syms)
for N, core, nfree, bound in [(30, [0], 3, 3), (60, [0], 2, 1), (60, [0, 10], 3, 3), (30, [0], 4, 3)]:
    a, ta, syms = scanner_hits(N, core, nfree, bound)
    b, tb = python_hits(N, core, nfree, bound, syms)
    extra = a - b
    missed = b - a
    worst = max(prime_order_count(N, list(c) + [f0] + list(rest))[0] for c, f0, rest in missed)
    print(N, core, nfree, bound, "scanner-only:", len(extra), "missed:", len(missed), "max number of prime-order symmetries among missed:", worst)
print("--- same cases with the full-count threshold made rigorous (bound large enough): N=60, bound 7; N=84, bound 11; N=132 bound 12")
for N, core, nfree, bound in [(60, [0], 3, 7), (84, [0], 3, 11), (132, [0], 2, 12), (140, [5, 7, 45, 63, 125], 1, 8), (120, [0], 3, 15)]:
    a, ta, syms = scanner_hits(N, core, nfree, bound)
    b, tb = python_hits(N, core, nfree, bound, syms)
    print(N, core, nfree, bound, "scanner:", len(a), ta, "python:", len(b), tb, "EQUAL" if a == b and ta == tb else "MISMATCH", flush=True)
