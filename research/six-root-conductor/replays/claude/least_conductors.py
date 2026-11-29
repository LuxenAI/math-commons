"""Exhaustive search for six-root maximizers (length 6, deficiency 12) of small conductor.

Tests the least-conductor table of exact-symmetry/equality.md (PR 161):
coset shape 5+1 -> 140, 4+2 -> 420, 4+1+1 -> 924, 3+3 -> 420, 3+1+1+1 -> 780,
and that at conductor 140 every maximizer is +-1 plus a Galois conjugate of
i(sqrt(-7) + sqrt(5))/2.  The search uses this folder's own structure theorem
(README.md, Lemmas 4-5 and the certificate), not the hand arguments of PR 161.

Structure (from |H(alpha)| = 12 = |PG(X)| and the class analysis):
a maximizer has a shortest presentation X of one of three types, where D5, D4
and D3 are the single-class configurations with PG = 12, 6 and 4.  Each is a
single Galois orbit of four rotation classes (checked at startup): halves of
(R7:R5), (R7:R3) and (R5:R3).
  I   X = eps*D5 + {rho},              the stabilizer fixes rho;
  II  X = eps*D4 + {rho, rho^s},       the stabilizer preserves the pair;
  III X = eps*D3 + {d, d^s, d^(s^2)},  the stabilizer permutes the triple.
In each type the stabilizer fixes b = eps * sum(D).  These facts give the
necessary filter used below.  Every surviving candidate is then decided
exactly: stabilizer, conductor and deficiency in Z[x]/(Phi_N), and minimal
length with core.is_minimal (extended from mu_2310 to arbitrary roots by
testing ratios).

Galois conjugation preserves conductor, deficiency and length, so D is fixed
to one representative and eps runs over all of mu_N.  D lies in mu_M with
M = 70, 42, 30, so N = lcm(2, c) must be divisible by M; the search runs over
every canonical conductor c <= LIMIT[type] with M | lcm(2, c).

Usage: python3 least_conductors.py   (about a minute; writes least_conductors.json)
"""

import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import gcd

from core import is_minimal, patterns
from cyclo import L0, canon, from_comp
from witness import Field

LIMIT = {"I": 420, "II": 924, "III": 780}
PRIMES2310 = (2, 3, 5, 7, 11)


def lcm(a, b):
    return a * b // gcd(a, b)


def cyclo_to_std(e):
    """cyclo.py exponent (prod zeta_p^(e mod p)) -> exponent of exp(2 pi i / 2310)."""
    return sum((e % p) * (L0 // p) for p in PRIMES2310) % L0


def std_to_cyclo(K):
    return from_comp(tuple(K * pow(L0 // p, -1, p) % p for p in PRIMES2310))


def extremal(n, order):
    with open("core_results.json") as f:
        d = json.load(f)
    reps = [r for r in d["at_threshold"] if r["n"] == n and r["order"] == order]
    units = [t for t in range(1, L0) if gcd(t, L0) == 1]
    first = tuple(reps[0]["X"])
    orbit = {canon([(t * e) % L0 for e in first]) for t in units}
    assert all(tuple(r["X"]) in orbit for r in reps), "not a single Galois orbit"
    M = reps[0]["M"]
    Mp = lcm(2, M)
    # exponents of exp(2 pi i / Mp)
    return Mp, [cyclo_to_std(e) * Mp // L0 for e in first]


def projective_group(Mp, D):
    """{t mod Mp : t(sum D) = zeta_Mp^k sum D} as a dict t -> k (exact)."""
    F = Field(Mp)
    out = {}
    for t in range(1, Mp):
        if gcd(t, Mp) != 1:
            continue
        img = F.vec([(t * d) % Mp for d in D])
        for k in range(Mp):
            if F.vec([(k + d) % Mp for d in D]) == img:
                out[t] = k
                break
    return out


def is_shortest(N, exps):
    """Exact shortness for roots exp(2 pi i k / N) via core.patterns: X is not
    shortest iff a sub-multiset is a rotation of a pattern; ratios inside a
    pattern lie in mu_2310."""
    pats = patterns(len(exps))
    n = len(exps)
    seen = set()
    for mask in range(1, 1 << n):
        sub = tuple(sorted(exps[i] for i in range(n) if mask >> i & 1))
        if len(sub) < 2 or sub in seen:
            continue
        seen.add(sub)
        k0 = sub[0]
        rat = [((k - k0) % N) * L0 for k in sub]
        if any(r % N for r in rat):
            continue  # some ratio is outside mu_2310: no relation of weight <= 12 contains it
        cyc = [std_to_cyclo(r // N) for r in rat]
        if canon(cyc) in pats:
            return False
    return True


_FIELDS = {}


def exact_invariants(N, exps):
    if N not in _FIELDS:
        _FIELDS[N] = Field(N)
    F = _FIELDS[N]
    a = F.vec(exps)
    units = [t for t in range(1, N) if gcd(t, N) == 1]
    H = {t for t in units if F.vec(F.act(t, exps)) == a}
    divisors = [d for d in range(1, N + 1) if N % d == 0]
    cond = next(d for d in divisors if all(t in H for t in units if (t - 1) % d == 0))
    cond = cond // 2 if cond % 4 == 2 else cond
    phi_c = sum(1 for i in range(1, cond + 1) if gcd(i, cond) == 1)
    return cond, len(H) * phi_c // len(units)


def coset_shape(N, exps):
    """Sizes of the classes of terms modulo mu_210 (ratio^210 = 1)."""
    groups = []
    for k in exps:
        for g in groups:
            if ((k - g[0]) * 210) % N == 0:
                g.append(k)
                break
        else:
            groups.append([k])
    return "+".join(map(str, sorted((len(g) for g in groups), reverse=True)))


def galois_key(N, exps):
    units = [t for t in range(1, N) if gcd(t, N) == 1]
    return min(tuple(sorted((t * e) % N for e in exps)) for t in units)


def canonical(c):
    return c // 2 if c % 4 == 2 else c


def search(kind, Mp, D, PG, limit, found, stats):
    for c in range(1, limit + 1):
        if c % 4 == 2:
            continue
        N = lcm(2, c)
        if N % Mp:
            continue
        units = [t for t in range(1, N) if gcd(t, N) == 1]
        scale = N // Mp
        Dn = [d * scale for d in D]
        for j in range(N):  # eps = zeta_N^j
            Sb = [t for t in units if (t % Mp) in PG and (j * (t - 1) + PG[t % Mp] * scale) % N == 0]
            if len(Sb) < 12:
                continue
            stats["eps passing"] += 1
            base = [(j + d) % N for d in Dn]
            cands = []
            # Sb is abelian, so the elements fixing rho fix its whole Sb-orbit.
            # Hence the set stabilizer of the pair (triple) has order 2|Fix| (3|Fix|),
            # where Fix depends only on the order m of rho.
            need = {"I": 12, "II": 6, "III": 4}[kind]
            for g in [g for g in range(1, N + 1) if N % g == 0]:
                m = N // g
                fix = [t for t in Sb if (t - 1) % m == 0]
                if len(fix) < need:
                    continue
                for k in range(0, N, g):
                    if gcd(k // g, m) != 1 and m > 1:
                        continue
                    if kind == "I":
                        cands.append((k,))
                        continue
                    order = 2 if kind == "II" else 3
                    sets = set()
                    for s_ in Sb:
                        orb, x = [k], k
                        for _ in range(order - 1):
                            x = (x * s_) % N
                            orb.append(x)
                        if len(set(orb)) == order and (x * s_) % N == k:
                            sets.add(tuple(sorted(orb)))
                    cands.extend(sets)
            for rest in set(cands):
                stats["filter survivors"] += 1
                exps = base + list(rest)
                cond, deficiency = exact_invariants(N, exps)
                if deficiency != 12:
                    continue
                if not is_shortest(N, exps):
                    stats["deficiency 12 but not shortest"] += 1
                    continue
                Nc = lcm(2, cond)
                ex = [(e * Nc) // N for e in exps]
                assert all((e * Nc) % N == 0 for e in exps)
                key = galois_key(Nc, ex)
                if key not in found:
                    found[key] = {"type": kind, "conductor": cond, "N": Nc,
                                  "shape": coset_shape(Nc, ex), "exponents": ex}


def main():
    types = {"I": extremal(5, 12), "II": extremal(4, 6), "III": extremal(3, 4)}
    found, stats = {}, Counter()
    for kind, (Mp, D) in types.items():
        PG = projective_group(Mp, D)
        expect = {"I": 12, "II": 6, "III": 4}[kind]
        assert len(PG) == expect, (kind, len(PG))
        print(f"type {kind}: D in mu_{Mp}, exponents {D}, |PG| = {len(PG)}, conductors <= {LIMIT[kind]}",
              flush=True)
        search(kind, Mp, D, PG, LIMIT[kind], found, stats)
    with open("least_conductors.json", "w") as f:
        json.dump({"limits": LIMIT, "stats": stats, "maximizers": list(found.values())}, f)
    print("search statistics:", dict(stats))
    by_shape = defaultdict(list)
    for v in found.values():
        by_shape[v["shape"]].append(v)
    print("maximizers found up to Galois conjugation, by coset shape modulo mu_210:")
    for shape in sorted(by_shape, key=lambda sh: min(v["conductor"] for v in by_shape[sh])):
        vs = by_shape[shape]
        cs = Counter(v["conductor"] for v in vs)
        print(f"  {shape:9s} least conductor {min(cs)}; conductors found {dict(sorted(cs.items()))}")
    at140 = [v for v in found.values() if v["conductor"] == 140]
    print("all maximizers of conductor 140 (exponents of zeta_140):")
    for v in at140:
        print("  ", v["shape"], v["exponents"])


if __name__ == "__main__":
    main()
