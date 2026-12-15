#!/usr/bin/env python3
"""Independent verifier for cert_m6_a8.json: K_{6,8}(s) >= 0 for all real s_0 < ... < s_5.

Python standard library only; exact integers and fractions.Fraction (no floats, math or numpy).
It does three things.
  * Python checks (second implementation): sha256, JSON/duplicate keys, m/a/D, the exact top list,
    its own tree parser with Fraction endpoints, leaf and minor counts, Cox-de Boor B-splines and
    the Eulerian identity. It also computes Bernstein columns by exact interpolation and checks every
    minor of the one-group leaves plus a random sample of minors, which must be >= 0.
  * The exhaustive exact sweep of every leaf minor runs in the C/GMP checker kcheck.c (built here),
    in 2 parallel parts under nice and a 4 GB address-space limit. Its self-tests also run.
    Its totals must match the Python counts.
  * Negative controls: an all-top-leaves (6,7) certificate and every split-node-to-leaf copy of
    this certificate must be rejected. So must malformed copies.
Run from the order6-kernel directory:  python3 -I -B verify/verify.py
Prints one line per check, then VERIFIED (exit 0) or FAILED (exit 1).
"""
import hashlib
import itertools
import json
import os
import random
import re
import resource
import subprocess
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CERT = os.path.join(ROOT, "cert_m6_a8.json")
SHA256 = "8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e"
M_EXP, A_EXP = 6, 8
SRC = os.path.join(HERE, "kcheck.c")
BUILD = os.path.join(HERE, "build")
BIN = os.path.join(BUILD, "kcheck")
LOGS = os.path.join(HERE, "logs")
NPARTS = 2  # shared machine: at most 2 processes at once

FAILS = []


def check(cid, ok, msg):
    print("CHECK %-5s %s : %s" % (cid, "PASS" if ok else "FAIL", msg), flush=True)
    if not ok:
        FAILS.append(cid)
    return ok


def limits():  # child processes: nice and 4 GB address space
    os.nice(10)
    resource.setrlimit(resource.RLIMIT_AS, (4000000000, 4000000000))


# ----------------------------------------------------------------------------- B-splines
def bspline(q, x):
    """Cardinal B-spline M_q(x), knots 0..q, by the Cox-de Boor recursion (exact)."""
    x = Fraction(x)
    vals = [Fraction(1) if 0 <= x - k < 1 else Fraction(0) for k in range(q)]  # M_1(x-k)
    for r in range(2, q + 1):
        vals = [((x - k) * vals[k] + (r - (x - k)) * (vals[k + 1] if k + 1 < len(vals) else 0)) / (r - 1)
                for k in range(q - r + 1)]
    return vals[0]


def solve(mat, rhs_cols):
    """Exact Gaussian elimination: returns X with mat X = rhs (columns)."""
    n = len(mat)
    a = [list(row) + [rc[i] for rc in rhs_cols] for i, row in enumerate(mat)]
    w = len(a[0])
    for c in range(n):
        p = next(i for i in range(c, n) if a[i][c] != 0)
        a[c], a[p] = a[p], a[c]
        piv = a[c][c]
        a[c] = [v / piv for v in a[c]]
        for i in range(n):
            if i != c and a[i][c] != 0:
                f = a[i][c]
                a[i] = [vi - f * vc for vi, vc in zip(a[i], a[c])]
    return [[a[i][n + k] for i in range(n)] for k in range(w - n)]


def det(mat):
    a = [list(r) for r in mat]
    n = len(a)
    d = Fraction(1)
    for c in range(n):
        p = next((i for i in range(c, n) if a[i][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            a[c], a[p] = a[p], a[c]
            d = -d
        d *= a[c][c]
        for i in range(c + 1, n):
            if a[i][c] != 0:
                f = a[i][c] / a[c][c]
                a[i] = [vi - f * vc for vi, vc in zip(a[i], a[c])]
    return d


_BETA = {}


def beta(lo, hi, m, a, D):
    """beta[i][j]: M_{a+i}(lo + (hi-lo) t) = sum_j beta[i][j] t^j (1-t)^(D-j), by interpolation
    at t = n/D (an independent route from the C checker's Taylor shift)."""
    key = (lo, hi, m, a, D)
    if key not in _BETA:
        nodes = [Fraction(n, D) for n in range(D + 1)]
        phi = [[t ** j * (1 - t) ** (D - j) for j in range(D + 1)] for t in nodes]
        rhs = [[bspline(a + i, lo + (hi - lo) * t) for t in nodes] for i in range(m)]
        _BETA[key] = solve(phi, rhs)
    return _BETA[key]


# ----------------------------------------------------------------------------- tree
class TreeError(Exception):
    pass


def parse_tree(top, codes, m, D):
    """Return (leaves, internal_spans). leaves: list of patterns (tuples of (lo,hi) Fractions);
    internal_spans: list of (start, end) code-index spans of internal-node subtrees."""
    leaves, spans = [], []
    pos = [0]

    def walk(pat):
        if pos[0] >= len(codes):
            raise TreeError("code list exhausted")
        code = codes[pos[0]]
        start = pos[0]
        pos[0] += 1
        if type(code) is not int:
            raise TreeError("non-integer code")
        if code == -1:
            leaves.append(pat)
            return
        if not 0 <= code < m:
            raise TreeError("code out of range")
        grp = [p for p in range(m) if pat[p] == pat[code]]
        if grp != list(range(grp[0], grp[0] + len(grp))):
            raise TreeError("group not contiguous")
        lo, hi = pat[code]
        mid = (lo + hi) / 2
        r = len(grp)
        for k in range(r, -1, -1):
            child = list(pat)
            for idx, p in enumerate(grp):
                child[p] = (lo, mid) if idx < k else (mid, hi)
            walk(tuple(child))
        spans.append((start, pos[0]))

    walk(tuple((Fraction(c), Fraction(c + 1)) for c in top))
    if pos[0] != len(codes):
        raise TreeError("code list not consumed exactly")
    return leaves, spans


def groups(pat):
    g = []
    for p in range(len(pat)):
        if p and pat[p] == pat[p - 1]:
            g[-1].append(p)
        else:
            g.append([p])
    return g


def nminors(pat, D):
    r = 1
    for g in groups(pat):
        r *= comb(D + 1, len(g))
    return r


def comb(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def leaf_minor(pat, J, m, a, D):
    cols = []
    for p, j in zip(range(m), J):
        B = beta(pat[p][0], pat[p][1], m, a, D)
        cols.append([B[i][j] for i in range(m)])
    return det([[cols[l][i] for l in range(m)] for i in range(m)])


def all_J(pat, D):
    per_group = [list(itertools.combinations(range(D + 1), len(g))) for g in groups(pat)]
    for choice in itertools.product(*per_group):
        yield tuple(j for part in choice for j in part)


def python_sign_of_reported(line, m, a, D):
    """Recompute, with the Python route, the minor named in a 'NEGATIVE MINOR:' line; return it."""
    ivs = re.findall(r"\((\d+),(\d+)/2\^(\d+)\)", line.split(" J=")[0])
    J = tuple(int(x) for x in re.search(r"J=\(([\d,]+)\)", line).group(1).split(","))
    pat = tuple((Fraction(int(c)) + Fraction(int(u), 2 ** int(e)), Fraction(int(c)) + Fraction(int(u) + 1, 2 ** int(e)))
                for c, u, e in ivs)
    assert len(pat) == m and len(J) == m
    return leaf_minor(pat, J, m, a, D)


# ----------------------------------------------------------------------------- C checker
def run(args, stdin_bytes=None, timeout=None):
    p = subprocess.run([BIN] + args, input=stdin_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       preexec_fn=limits, timeout=timeout)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def main():
    t0 = time.monotonic_ns()
    os.makedirs(LOGS, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    raw = open(CERT, "rb").read()
    check("P0", hashlib.sha256(raw).hexdigest() == SHA256, "sha256(cert_m6_a8.json) = %s" % hashlib.sha256(raw).hexdigest())

    def no_dup(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate key")
        return dict(pairs)

    cert = json.loads(raw, object_pairs_hook=no_dup, parse_float=lambda s: ("FLOAT", s))
    m, a, D = cert["m"], cert["a"], cert["D"]
    ok = all(type(v) is int for v in (m, a, D)) and (m, a, D) == (M_EXP, A_EXP, A_EXP + M_EXP - 2)
    check("P1", ok, "JSON parsed without duplicate keys; m=%r a=%r D=%r (claim: m=6, a=8, D=a+m-2=12)" % (m, a, D))
    tops_exp = [list(c) for c in itertools.combinations_with_replacement(range(D + 1), m)]
    check("P2", cert["tops"] == tops_exp and all(type(x) is int for t in cert["tops"] for x in t),
          "tops == all %d nondecreasing tuples in {0..%d}^%d (combinations_with_replacement order)" % (len(tops_exp), D, m))

    # own tree parse with Fraction endpoints
    trees = cert["tree"]
    ok = isinstance(trees, list) and len(trees) == len(tops_exp)
    all_leaves, all_spans = [], []
    nleaves = ninternal = nmin = 0
    err = ""
    if ok:
        for t, (top, codes) in enumerate(zip(cert["tops"], trees)):
            try:
                if not isinstance(codes, list):
                    raise TreeError("not a list")
                lv, sp = parse_tree(top, codes, m, D)
            except TreeError as e:
                ok, err = False, "top %d: %s" % (t, e)
                break
            nleaves += len(lv)
            ninternal += len(sp)
            all_spans.extend((t, s) for s in sp)
            for pat in lv:
                all_leaves.append((t, pat))
                nmin += nminors(pat, D)
    check("P3", ok, "Python tree parse (Fraction endpoints, midpoint halving of whole groups, children k=r..0, "
          "every list consumed exactly)%s: leaves=%d internal=%d minors=%d" % (" " + err if err else "", nleaves, ninternal, nmin))

    # Eulerian identity with Cox-de Boor
    eul = {1: [1]}
    for n in range(2, 14):
        prev = eul[n - 1] + [0]
        eul[n] = [(k + 1) * prev[k] + ((n - k) * prev[k - 1] if k else 0) for k in range(n)]
    ok = True
    for n in range(1, 9):
        cnt = [0] * n
        for perm in itertools.permutations(range(n)):
            cnt[sum(perm[i] > perm[i + 1] for i in range(n - 1))] += 1
        ok &= cnt == eul[n]
    fact = 1
    for N in range(0, 13):
        fact *= (N + 1)
        for k in range(-1, N + 2):
            want = eul[N + 1][k] if 0 <= k <= N else 0
            ok &= fact * bspline(N + 2, k + 1) == want
    check("P4", ok, "E(N,k) = (N+1)! M_{N+2}(k+1), 0<=N<=12, -1<=k<=N+1 (Cox-de Boor; E by permutation count n<=8 and recurrence n<=13)")

    # independent minors in Python
    rng = random.Random(20261215)
    one_group = [(t, pat) for t, pat in all_leaves if len(groups(pat)) == 1]
    nneg = nz = npos = 0
    for t, pat in one_group:
        for J in all_J(pat, D):
            v = leaf_minor(pat, J, m, a, D)
            nneg += v < 0
            nz += v == 0
            npos += v > 0
    check("P5", nneg == 0, "Python: all %d minors of the %d one-group leaves (6 points in one interval) are >= 0 (pos %d, zero %d, neg %d)"
          % (npos + nz + nneg, len(one_group), npos, nz, nneg))
    nneg = ns = 0
    fine = [x for x in all_leaves if any(iv[1] - iv[0] != 1 for iv in x[1])]
    sample = [rng.choice(all_leaves) for _ in range(1500)] + [rng.choice(fine) for _ in range(500)] if fine else []
    for t, pat in sample:
        per_group = [sorted(rng.sample(range(D + 1), len(g))) for g in groups(pat)]
        J = tuple(j for part in per_group for j in part)
        nneg += leaf_minor(pat, J, m, a, D) < 0
        ns += 1
    check("P6", nneg == 0 and ns == 2000, "Python: %d random minors (1500 from random leaves, 500 from subdivided leaves) are >= 0, Bernstein columns by exact interpolation" % ns)

    # build and run the C checker
    cc = subprocess.run(["gcc", "-O2", "-Wall", "-Wextra", "-o", BIN, SRC, "-lgmp"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    gccv = subprocess.run(["gcc", "--version"], stdout=subprocess.PIPE).stdout.decode().splitlines()[0]
    check("B0", cc.returncode == 0 and not cc.stdout.strip(), "built verify/build/kcheck from verify/kcheck.c with %s, no warnings" % gccv)
    if cc.returncode:
        print(cc.stdout.decode())
        print("FAILED")
        return 1

    rc, out, errtxt = run([CERT, "--m", "6", "--a", "8", "--nosweep", "--selftest", "1"])
    open(os.path.join(LOGS, "selftest.txt"), "w").write(out + errtxt)
    for line in out.splitlines():
        if line.startswith("CHECK"):
            print("  C:", line)
    ok = rc == 0 and "ALL CHECKS PASSED" in out
    for cid in ("C0", "C1", "C2", "C3a", "C3b", "C3c", "C5a", "C4", "C8a", "C8b"):
        ok &= re.search(r"^CHECK %s\s+PASS" % re.escape(cid), out, re.M) is not None
    check("C-ST", ok, "C checker format checks and self-tests C0-C5a, C4, C8a, C8b (log: verify/logs/selftest.txt)")
    mt = re.search(r"TOTAL leaves=(\d+) internal=(\d+) nodes=\d+ minors_expected=(\d+)", out)
    check("X1", mt is not None and tuple(int(x) for x in mt.groups()) == (nleaves, ninternal, nmin),
          "C and Python agree: leaves=%d internal=%d minors=%d" % (nleaves, ninternal, nmin))

    # exhaustive sweep, NPARTS processes in parallel
    procs = []
    for P in range(NPARTS):
        f = open(os.path.join(LOGS, "sweep_part%d.txt" % P), "w")
        pr = subprocess.Popen([BIN, CERT, "--m", "6", "--a", "8", "--part", "%d/%d" % (P, NPARTS)], stdout=f,
                              stderr=subprocess.STDOUT, preexec_fn=limits)
        procs.append((pr, f))
    tot = dict(tops=0, leaves=0, minors=0, visited=0, pos=0, zero=0, neg=0, pruned=0, zero_leaves=0, mpz_leaves=0)
    ok = True
    for P, (pr, f) in enumerate(procs):
        rc = pr.wait()
        f.close()
        out = open(os.path.join(LOGS, "sweep_part%d.txt" % P)).read()
        sm = re.search(r"^SWEEP part=\S+ (.*?) maxbits=(\d+) W:(.*)$", out, re.M)
        ok &= rc == 0 and "ALL CHECKS PASSED" in out and sm is not None
        if sm:
            kv = dict(x.split("=") for x in sm.group(1).split())
            for k in tot:
                tot[k] += int(kv[k])
            print("  C: part %d: %s maxbits=%s W-histogram:%s" % (P, sm.group(1), sm.group(2), sm.group(3).split(" intervals")[0]))
        tm = re.search(r"^TIME (\d+)s", out, re.M)
        print("  C: part %d exit %d, %s s" % (P, rc, tm.group(1) if tm else "?"))
    ok &= tot["neg"] == 0 and tot["tops"] == len(tops_exp) and tot["leaves"] == nleaves and tot["minors"] == nmin
    ok &= tot["visited"] + tot["pruned"] == nmin and tot["visited"] == tot["pos"] + tot["zero"]
    check("C6", ok, "every leaf minor exactly >= 0: %d minors over %d leaves of %d tops; visited %d (pos %d, zero %d, neg %d) + zero-pruned %d"
          % (tot["minors"], tot["leaves"], tot["tops"], tot["visited"], tot["pos"], tot["zero"], tot["neg"], tot["pruned"]))
    check("C7", tot["leaves"] == nleaves == 18734 and ninternal == 41 and nmin == 29615323530,
          "counts: leaves %d, internal nodes %d, nodes %d, leaf minors %d (independently recomputed in Python and C)" % (nleaves, ninternal, nleaves + ninternal, nmin))
    check("C5", tot["zero_leaves"] > 0 and tot["neg"] == 0,
          "K==0 region: columns vanish outside [0,13) (C5a); %d leaves have all minors exactly 0 (K identically 0 there) and pass" % tot["zero_leaves"])

    # ------------------------------------------------------------------ negative controls
    # N1: all-top-leaves certificate for (6,7)
    tops67 = [list(c) for c in itertools.combinations_with_replacement(range(12), 6)]
    c67 = json.dumps({"m": 6, "a": 7, "D": 11, "tops": tops67, "tree": [[-1] for _ in tops67]}).encode()
    rc, out, _ = run(["-", "--m", "6", "--a", "7"], c67)
    open(os.path.join(LOGS, "negctl_m6_a7.txt"), "w").write(out)
    first = re.search(r"^NEGATIVE MINOR: .*$", out, re.M)
    ok = rc == 1 and first is not None and re.search(r"^CHECK C2\s+PASS", out, re.M) is not None
    ok = ok and python_sign_of_reported(first.group(0), 6, 7, 11) < 0
    check("N1", ok, "all-top-leaves (6,7) certificate (%d tops) parses but is REJECTED (minor re-confirmed < 0 in Python): %s" % (len(tops67), first.group(0)[:160] if first else "no negative minor"))

    # N2: each split node turned into a leaf (subtree removed): must be rejected by a negative minor
    nrej = 0
    lines = []
    for t, (s, e) in all_spans:
        codes = trees[t]
        bad = dict(cert)
        bad_tree = list(trees)
        bad_tree[t] = codes[:s] + [-1] + codes[e:]
        bad["tree"] = bad_tree
        rc, out, _ = run(["-", "--m", "6", "--a", "8", "--tops", str(t)], json.dumps(bad).encode())
        neg = re.search(r"^NEGATIVE MINOR: .*$", out, re.M)
        good = rc == 1 and neg is not None and re.search(r"^CHECK C2\s+PASS", out, re.M) is not None
        good = good and python_sign_of_reported(neg.group(0), m, a, D) < 0  # independent confirmation
        nrej += good
        lines.append("top %d span %d:%d -> %s | %s" % (t, s, e, "REJECTED" if good else "NOT REJECTED", neg.group(0) if neg else out[-300:]))
    open(os.path.join(LOGS, "negctl_split_to_leaf.txt"), "w").write("\n".join(lines) + "\n")
    check("N2", len(all_spans) > 0 and nrej == len(all_spans),
          "%d of %d copies with one split node turned into a leaf (subtree removed) are REJECTED by a negative leaf minor, each re-confirmed < 0 by the Python route (log: verify/logs/negctl_split_to_leaf.txt)" % (nrej, len(all_spans)))

    # N3: malformed copies
    t, (s, e) = all_spans[0]
    bad = dict(cert)
    bt = list(trees)
    bt[t] = trees[t][:s] + [-1] + trees[t][s + 1:]  # code replaced, subtree left behind
    bad["tree"] = bt
    rc1, out1, _ = run(["-", "--m", "6", "--a", "8", "--nosweep"], json.dumps(bad).encode())
    try:
        parse_tree(cert["tops"][t], bt[t], m, D)
        py_rej = False
    except TreeError:
        py_rej = True
    bad = dict(cert)
    bad["tops"] = cert["tops"][:-1]
    bad["tree"] = trees[:-1]
    rc2, out2, _ = run(["-", "--m", "6", "--a", "8", "--nosweep"], json.dumps(bad).encode())
    bad = dict(cert)
    bad["a"] = 9
    bad["D"] = 13
    rc3, out3, _ = run(["-", "--m", "6", "--a", "8", "--nosweep"], json.dumps(bad).encode())
    dup = raw.replace(b'"m": 6,', b'"m": 6, "tree": [],', 1)
    rc4, out4, _ = run(["-", "--m", "6", "--a", "8", "--nosweep"], dup)
    ok = (rc1 == 1 and re.search(r"^CHECK C2\s+FAIL", out1, re.M) and py_rej and rc2 == 1 and re.search(r"^CHECK C1\s+FAIL", out2, re.M)
          and rc3 == 1 and re.search(r"^CHECK C0\s+FAIL", out3, re.M) and rc4 == 1 and "duplicate key" in out4 and dup != raw)
    check("N3", bool(ok), "malformed copies REJECTED: leaf code with orphaned subtree (C and Python parsers), missing top, wrong a, duplicate 'tree' key")

    el = (time.monotonic_ns() - t0) // 10 ** 9
    print("elapsed %d s" % el)
    if FAILS:
        print("FAILED: %s" % ", ".join(FAILS))
        return 1
    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
