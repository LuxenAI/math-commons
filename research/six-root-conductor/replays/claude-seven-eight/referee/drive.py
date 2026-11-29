"""Driver for scan.c: exact core symmetries, parallel launch, exact re-check of every hit."""
import os, sys, subprocess, cmath, math, time, json
from math import gcd
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_CLAUDE = os.path.join(HERE, "..", "..", "claude")

def factor(n):
    out = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out

def euler_phi(n):
    r = n
    for p in factor(n):
        r -= r // p
    return r

def exact_vanish(terms, N):
    """terms: dict exponent -> integer coefficient; exact test of sum c_e zeta_N^e = 0."""
    terms = {e % N: c for e, c in terms.items() if c}
    # merge
    if not terms:
        return True
    if N == 1:
        return sum(terms.values()) == 0
    f = factor(N)
    p = max(f)
    if f[p] >= 2:
        # zeta_N^e = zeta_N^j * zeta_{N/p}^{(e-j)/p}, j = e mod p; 1, zeta_N, .., zeta_N^{p-1} basis over Q_{N/p}
        groups = {}
        for e, c in terms.items():
            j = e % p
            groups.setdefault(j, {})
            k = (e - j) // p
            groups[j][k] = groups[j].get(k, 0) + c
        return all(exact_vanish(g, N // p) for g in groups.values())
    # p exactly divides N: e = a*(N/p)*u + p*b ... use CRT: zeta_N^e = zeta_p^(e*inv(N/p) mod p) * zeta_{N/p}^(e*inv(p) mod N/p)
    m = N // p
    ip = pow(p, -1, m) if m > 1 else 0
    im = pow(m, -1, p)
    groups = {a: {} for a in range(p)}
    for e, c in terms.items():
        a = e * im % p
        b = e * ip % m if m > 1 else 0
        groups[a][b] = groups[a].get(b, 0) + c
    g0 = groups[0]
    for a in range(1, p):
        diff = dict(groups[a])
        for b, c in g0.items():
            diff[b] = diff.get(b, 0) - c
        if not exact_vanish(diff, m):
            return False
    return True

def exact_proj_syms(N, exps):
    """Exact list of (t, k): t(S) = zeta_N^k S (N even)."""
    assert N % 2 == 0
    z = lambda e: cmath.exp(2j * math.pi * (e % N) / N)
    S = sum(z(e) for e in exps)
    out = []
    if abs(S) < 1e-9:
        d = {}
        for e in exps:
            d[e % N] = d.get(e % N, 0) + 1
        if exact_vanish(d, N):
            return None
    for t in range(1, N):
        if gcd(t, N) != 1:
            continue
        St = sum(z(t * e) for e in exps)
        if abs(abs(St) - abs(S)) > 1e-7:
            continue
        ang = cmath.phase(St / S) * N / (2 * math.pi)
        k = round(ang)
        if abs(ang - k) > 1e-4:
            continue
        d = {}
        for e in exps:
            d[(t * e) % N] = d.get((t * e) % N, 0) + 1
            d[(k + e) % N] = d.get((k + e) % N, 0) - 1
        if exact_vanish(d, N):
            out.append((t, k % N))
    return out

def ratio_conductor(N, exps):
    g = N
    for e in exps:
        g = gcd(g, (e - exps[0]) % N)
    return N // g

def exact_pg(N, exps):
    syms = exact_proj_syms(N, exps)
    if syms is None:
        return None
    M = ratio_conductor(N, exps)
    num = len(syms) * euler_phi(M)
    den = euler_phi(N)
    assert num % den == 0
    return num // den, M

# ---- shortness through Mann classes (Lemma 9.1 of the note) with the repository's pattern test
_rep = {}
def repo():
    if not _rep:
        cwd = os.getcwd()
        sys.path.insert(0, REPO_CLAUDE)
        os.chdir(REPO_CLAUDE)
        import core, cyclo, least_conductors
        os.chdir(cwd)
        _rep.update(core=core, cyclo=cyclo, lc=least_conductors)
    return _rep

def mann_classes(N, exps):
    def sqfree_smooth(order):
        for p in (2, 3, 5, 7, 11, 13):
            if order % p == 0:
                order //= p
        return order == 1
    classes = []
    for k in exps:
        for c in classes:
            if sqfree_smooth(N // gcd((k - c[0]) % N, N)):
                c.append(k)
                break
        else:
            classes.append([k])
    return classes

def shortness(N, exps):
    """('short' | 'not short' | 'passes incomplete test', class sizes).  Complete when every Mann
    class has at most 6 terms and ratios within a class avoid 13 (relations.json covers mu_2310)."""
    r = repo()
    cls = mann_classes(N, exps)
    complete = True
    for c in cls:
        if not r["lc"].is_shortest(N, c):
            return "not short", sorted(len(c) for c in cls)
        if len(c) > 6:
            complete = False
    return ("short" if complete else "passes incomplete test"), sorted(len(c) for c in cls)

def run(tag, N, core, nfree, bound, nparts=10, use_syms=True):
    t0 = time.time()
    symfile = "-"
    if use_syms and core:
        syms = exact_proj_syms(N, core)
        symfile = os.path.join(HERE, f"sym_{tag}.txt")
        with open(symfile, "w") as f:
            for t, k in syms:
                f.write(f"{t} {k}\n")
        cpg = len(syms) * euler_phi(ratio_conductor(N, core)) // euler_phi(N)
        print(f"[{tag}] core {core} in mu_{N}: {len(syms)} projective symmetries in (Z/{N})^*, |PG(core)| = {cpg}", flush=True)
    procs = []
    for part in range(nparts):
        cmd = [os.path.join(HERE, "scan"), str(N), str(nfree), str(bound), str(part), str(nparts), symfile] + [str(c) for c in core]
        fo = open(os.path.join(HERE, "tmp", f"{tag}_{part}.out"), "w")
        fe = open(os.path.join(HERE, "tmp", f"{tag}_{part}.err"), "w")
        procs.append((subprocess.Popen(cmd, stdout=fo, stderr=fe), fo, fe))
    hits, zeros, total, stage2, maxpg = [], [], 0, 0, 0
    hist = Counter()
    info = ""
    for p, fo, fe in procs:
        p.wait()
    outs = []
    for p, fo, fe in procs:
        fo.close(); fe.close()
        err = open(fe.name).read()
        info = err.strip().splitlines()[-1] if err.strip() else info
        if p.returncode != 0:
            print("scan failed:", err)
            raise SystemExit(1)
        outs.append(fo.name)
    for name in outs:
        for line in open(name):
            w = line.split()
            if w[0] == "HIT":
                kv = dict(x.split("=") for x in w[1:4])
                hits.append((int(kv["pg"]), int(kv["M"]), [int(x) for x in w[w.index("exps:") + 1:]]))
            elif w[0] == "ZERO":
                zeros.append([int(x) for x in w[1:]])
            elif w[0] == "DONE":
                kv = dict(x.split("=") for x in w if "=" in x and not x.startswith("hist"))
                total += int(kv["total"]); stage2 += int(kv["stage2"]); maxpg = max(maxpg, int(kv["maxpg"]))
                for x in w[w.index("hist(top):") + 1:]:
                    a, b = x.split(":")
                    hist[int(a)] += int(b)
    print(f"[{tag}] {info}")
    print(f"[{tag}] configurations {total}, full counts {stage2}, largest modular |PG| {maxpg}, top of histogram {dict(sorted(hist.items(), reverse=True)[:6])}")
    # every hit: shortness first (a found pattern is a proof of non-shortness); exact |PG| only for the rest
    res = Counter()
    worst = []
    for mpg, M, X in hits:
        sh, sizes = shortness(N, X)
        if sh == "not short":
            res[("modular |PG|", mpg, "M", M, sh, tuple(sizes))] += 1
            continue
        r = exact_pg(N, X)
        if r is None:
            res["exactly zero"] += 1
            continue
        pg, M2 = r
        if pg <= bound:
            res["modular false positive"] += 1
            continue
        res[("exact |PG|", pg, "M", M2, sh, tuple(sizes))] += 1
        worst.append((pg, M2, sh, sizes, X))
    for X in zeros:
        r = exact_pg(N, X)
        if r is None:
            res["zero sum (exact)"] += 1
        else:
            pg, M2 = r
            sh, sizes = shortness(N, X)
            res[("modular zero", pg, M2, sh)] += 1
            if pg > bound and sh != "not short":
                worst.append((pg, M2, sh, sizes, X))
    print(f"[{tag}] hits above {bound}: {len(hits)}; classification: {dict(res)}")
    print(f"[{tag}] COUNTEREXAMPLE CANDIDATES (|PG| > {bound}, not shown to be non-shortest): {len(worst)}")
    for w in worst[:20]:
        print("    ", w)
    print(f"[{tag}] time {time.time() - t0:.1f}s", flush=True)
    return worst, hist

if __name__ == "__main__":
    pass
