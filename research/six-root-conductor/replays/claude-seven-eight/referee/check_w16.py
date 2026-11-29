"""Independent re-run of the weight-16 case: all 8-term halves of the weight-16 relations with largest
prime 11 (Lemma P list), sigma-filter in floating point, exact |PG| and shortness for the survivors."""
import cmath, math
from itertools import combinations
from collections import Counter
from drive import *
N = 2310
Z = [cmath.exp(2j * math.pi * k / N) for k in range(N)]
z11 = lambda j: 210 * j % N
z5 = lambda a: 462 * a % N
z3 = lambda a: 770 * a % N
z7 = lambda a: 330 * a % N
NEG = 1155
def vanish(X):
    d = {}
    for e in X: d[e % N] = d.get(e % N, 0) + 1
    return exact_vanish(d, N)
PAIR = [(NEG + z3(1)) % N, (NEG + z3(2)) % N]          # -zeta_3, -zeta_3^2, sum 1
R53 = [z5(a) for a in range(1, 5)] + PAIR
assert vanish(R53)
def cols_from(rel):
    out = set()
    for w in set(rel):
        rest = list(rel); rest.remove(w)
        T = tuple(sorted((e - w + NEG) % N for e in rest))
        assert vanish(list(T) + [NEG])
        out.add(T)
    return out
c1 = [tuple(sorted(PAIR))]
c3 = [tuple(sorted((NEG + z5(a)) % N for a in range(1, 5)))]
c4 = sorted(cols_from(R53))
R7 = [z7(a) for a in range(7)]
R52a = [z5(a) for a in (2, 3, 4)] + [(z5(a) + p) % N for a in (0, 1) for p in PAIR]
R52b = [z5(a) for a in (1, 3, 4)] + [(z5(a) + p) % N for a in (0, 2) for p in PAIR]
assert vanish(R7) and vanish(R52a) and vanish(R52b)
c5 = sorted(cols_from(R7) | cols_from(R52a) | cols_from(R52b))
print("cost-4 sets", len(c4), "cost-5 sets", len(c5))
def rel(cols):
    out = []
    for j in range(11):
        for t in cols.get(j, (0,)):
            out.append((z11(j) + t) % N)
    assert vanish(out) and len(out) == 16
    return out
rels = []
for cs in combinations(range(1, 11), 4):
    rels.append(rel({j: c1[0] for j in (0,) + cs}))
for a, b in combinations(range(1, 11), 2):
    rels.append(rel({0: c3[0], a: c1[0], b: c1[0]}))
for T in c4:
    for a in range(1, 11):
        rels.append(rel({0: T, a: c1[0]}))
for T in c5:
    rels.append(rel({0: T}))
print("relations", len(rels))
TS = 631
assert TS % 11 == 4 and TS % 210 == 1
surv = {}
total = 0
for V in rels:
    zv = [Z[e] for e in V]; zs = [Z[TS * e % N] for e in V]
    for idx in combinations(range(16), 8):
        total += 1
        s = 0; t = 0
        for i in idx:
            s += zv[i]; t += zs[i]
        a = abs(s)
        if a < 1e-9 or abs(abs(t) - a) > 1e-8:
            continue
        ang = cmath.phase(t / s) * N / (2 * math.pi)
        if abs(ang - round(ang)) > 1e-5:
            continue
        X = [V[i] for i in idx]
        v0 = min(X)
        key = min(tuple(sorted((e - v) % N for e in X)) for v in set(X))
        surv.setdefault(key, X)
print("halves", total, "sigma-survivors up to rotation", len(surv))
table = Counter()
for X in surv.values():
    r = exact_pg(N, list(X))
    sh, _ = shortness(N, list(X))
    table[(r[0], r[1], sh)] += 1
for k in sorted(table):
    print("  ", k, table[k])
print("above 36 and not shown non-shortest:", sum(v for k, v in table.items() if k[0] > 36 and k[2] != "not short"))
