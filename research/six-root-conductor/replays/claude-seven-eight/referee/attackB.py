"""Exhaust case 2 of Theorems 7 and 8 inside mu_2310 without Lemmas C, sigma, Q:
   (i)   n = 7: every 6-term half D of (R11:R3) plus one arbitrary root of mu_2310;
   (ii)  n = 8: every 6-term half D of (R11:R3) plus two arbitrary roots of mu_2310;
   (iii) n = 8: every 7-term half D of a weight-14 relation with largest prime 11 plus one root.
Standard exponents mod 2310: zeta_11^j = 210 j, zeta_6 = 385, zeta_5^a = 462 a, -1 = 1155."""
import sys, subprocess, os
from itertools import combinations
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from drive import *

N = 2310
z11 = lambda j: (210 * j) % N
PAIR = [385, 1925]                      # zeta_6, zeta_6^-1 (sum 1)
C3 = [(1155 + 462 * a) % N for a in range(1, 5)]   # -zeta_5^a (sum 1)

def rel(cols):
    out = []
    for j in range(11):
        for t in cols.get(j, [0]):
            out.append((z11(j) + t) % N)
    d = {}
    for e in out:
        d[e] = d.get(e, 0) + 1
    assert exact_vanish(d, N)
    return out

def canon(X):
    best = None
    for v in set(X):
        t = tuple(sorted((e - v) % N for e in X))
        if best is None or t < best:
            best = t
    return best

def scan_one(args):
    core, nfree, bound = args
    cmd = [os.path.join(HERE, "scan"), str(N), str(nfree), str(bound), "0", "1", "-"] + [str(c) for c in core]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    hits = []; total = 0; mx = 0
    for line in p.stdout.splitlines():
        w = line.split()
        if w[0] == "HIT":
            kv = dict(x.split("=") for x in w[1:4])
            hits.append((int(kv["pg"]), int(kv["M"]), [int(x) for x in w[w.index("exps:") + 1:]]))
        elif w[0] == "ZERO":
            hits.append((-1, 0, [int(x) for x in w[1:]]))
        elif w[0] == "DONE":
            kv = dict(x.split("=") for x in w if "=" in x and not x.startswith("hist"))
            total = int(kv["total"]); mx = int(kv["maxpg"])
    return hits, total, mx

def campaign(tag, cores, nfree, bound):
    t0 = time.time()
    res = Counter(); worst = []; total = 0; mx = 0; nh = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        for hits, tot, m in ex.map(scan_one, [(c, nfree, bound) for c in cores]):
            total += tot; mx = max(mx, m)
            for mpg, M, X in hits:
                nh += 1
                if mpg == -1:
                    r = exact_pg(N, X)
                    if r is None:
                        res["zero sum"] += 1
                        continue
                sh, sizes = shortness(N, X)
                if sh == "not short":
                    res[("modular |PG|", mpg, "M", M, sh)] += 1
                    continue
                r = exact_pg(N, X)
                if r is None or r[0] <= bound:
                    res["false positive or zero"] += 1
                    continue
                res[("exact |PG|", r[0], "M", r[1], sh)] += 1
                worst.append((r[0], r[1], sh, X))
    print(f"[{tag}] cores {len(cores)}, configurations {total}, largest modular |PG| among full counts {mx}, hits above {bound}: {nh}")
    print(f"[{tag}] classification: {dict(res)}")
    print(f"[{tag}] COUNTEREXAMPLE CANDIDATES: {len(worst)}")
    for w in worst[:20]:
        print("    ", w)
    print(f"[{tag}] time {time.time() - t0:.1f}s", flush=True)

if __name__ == "__main__":
    which = sys.argv[1:]
    r12 = rel({0: PAIR})
    assert len(r12) == 12
    h6 = sorted({canon([r12[i] for i in idx]) for idx in combinations(range(12), 6)})
    print("6-term halves of (R11:R3) up to rotation:", len(h6), flush=True)
    if "i" in which:
        campaign("B-i  n=7  D6+1", h6, 1, 24)
    if "ii" in which:
        campaign("B-ii n=8  D6+2", h6, 2, 36)
    if "iii" in which:
        rels14 = [rel({0: C3})] + [rel({0: PAIR, a: PAIR, b: PAIR}) for a, b in combinations(range(1, 11), 2)]
        assert all(len(r) == 14 for r in rels14)
        h7 = set()
        for r in rels14:
            for idx in combinations(range(14), 7):
                h7.add(canon([r[i] for i in idx]))
        h7 = sorted(h7)
        print("7-term halves of the 46 weight-14 relations up to rotation:", len(h7), flush=True)
        campaign("B-iii n=8 D7+1", h7, 1, 36)
