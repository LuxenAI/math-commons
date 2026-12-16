#!/usr/bin/env python3
"""Independent exact verifier for the brenti-order5 certificates.

  cert/neville_N60.json      (Theorem B: E_60 is a product of I + m e_{i,i-1}, m >= 0)
  cert/column_tail_K16.json  (Theorem A input: D(r,k) > 0 for 1 <= k <= 16, all r >= k)

Standard library only; integers and fractions.Fraction; no floats, no math module.
Usage: python3 -I -B verify.py [CERT_DIR] [--workers N]
Checklist and arguments: VERIFIER.md in this directory.
"""
import itertools
import os
import json
import re
import sys
import time
from fractions import Fraction

DEFAULT_CERT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../runs/brenti-order5/20261215-081123-41c0/work/cert")

FAILURES = []


def report(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg, flush=True)
    if not ok:
        FAILURES.append(msg)
    return ok


def note(msg):
    print("NOTE " + msg, flush=True)


# ---------------------------------------------------------------- parsing ---------------

class CertError(Exception):
    pass


def _no_dup_pairs(pairs):
    d = {}
    for key, val in pairs:
        if key in d:
            raise CertError("duplicate JSON key %r" % key)
        d[key] = val
    return d


def _bad_constant(name):
    raise CertError("non-finite JSON constant %s" % name)


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    # parse_float=Fraction: decimal strings become exact rationals, no float is ever created
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_float=Fraction,
                      parse_constant=_bad_constant)


RAT_RE = re.compile(r"^(-?)([0-9]+)/([0-9]+)$")


def gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def parse_rat(s):
    """Strict 'p/q' parser: q > 0, gcd(p, q) = 1. Returns Fraction or raises CertError."""
    if type(s) is not str:
        raise CertError("rational is not a string: %r" % (s,))
    mt = RAT_RE.match(s)
    if not mt:
        raise CertError("malformed rational %r" % s[:40])
    p = int(mt.group(2))
    q = int(mt.group(3))
    if mt.group(1) == "-":
        p = -p
    if q <= 0:
        raise CertError("non-positive denominator in %r" % s[:40])
    if gcd(p, q) != 1:
        raise CertError("rational not reduced: %r" % s[:40])
    return Fraction(p, q)


def is_int(x):
    return type(x) is int  # excludes bool


# ---------------------------------------------------------------- Eulerian numbers -------

def eulerian_table(nrows, ncols):
    """E(n,k) for 0 <= n < nrows, 0 <= k <= min(n, ncols-1), by the statement's recurrence.
    Truncation is exact: column k of row n only uses columns k, k-1 of row n-1."""
    E = [[1]]
    for n in range(1, nrows):
        prev = E[-1]
        row = []
        for k in range(min(n, ncols - 1) + 1):
            a = prev[k] if k < len(prev) else 0          # E(n-1,k), zero if k > n-1
            b = prev[k - 1] if k >= 1 else 0             # E(n-1,k-1), zero if k-1 < 0
            row.append((k + 1) * a + (n - k + 1) * b)
        E.append(row)
    return E


def Eval(E, n, k):
    if k < 0 or k > n:
        return 0
    return E[n][k]


def binom(n, r):
    if r < 0 or r > n:
        return 0
    num = 1
    den = 1
    for t in range(r):
        num *= n - t
        den *= t + 1
    return num // den


def closed_form(n, k):
    """sum_{t=0..k} (-1)^t C(n+2,t) (k+1-t)^(n+1)  (the formula used in C2/C4)."""
    s = 0
    for t in range(k + 1):
        term = binom(n + 2, t) * (k + 1 - t) ** (n + 1)
        s += -term if t % 2 else term
    return s


# ---------------------------------------------------------------- determinants -----------

def bareiss_det(M):
    """Exact fraction-free determinant of a square integer matrix (Bareiss, with row swaps)."""
    A = [list(r) for r in M]
    n = len(A)
    if n == 0:
        return 1
    sign = 1
    prev = 1
    for s in range(n - 1):
        if A[s][s] == 0:
            for t in range(s + 1, n):
                if A[t][s] != 0:
                    A[s], A[t] = A[t], A[s]
                    sign = -sign
                    break
            else:
                return 0
        p = A[s][s]
        As = A[s]
        for i in range(s + 1, n):
            Ai = A[i]
            f = Ai[s]
            for j in range(s + 1, n):
                v = p * Ai[j] - f * As[j]
                q, rem = divmod(v, prev)
                if rem:
                    raise AssertionError("Bareiss division not exact")
                Ai[j] = q
        prev = p
    return sign * A[n - 1][n - 1]


def fraction_det(M):
    """Independent determinant by Gaussian elimination over Fraction (for self-tests)."""
    A = [[Fraction(x) for x in r] for r in M]
    n = len(A)
    det = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        det *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for j in range(c, n):
                    A[r][j] -= f * A[c][j]
    return det


def lcg(seed):
    x = seed
    while True:
        x = (6364136223846793005 * x + 1442695040888963407) % (1 << 64)
        yield x >> 33


# ---------------------------------------------------------------- Neville certificate ----

def neville_validate(data, N_expected):
    """Structural validation. Returns (list of (ok,msg), steps or None)."""
    out = []
    if not isinstance(data, dict) or set(data.keys()) != {"N", "steps"}:
        out.append((False, "neville: top-level keys are exactly {N, steps}"))
        return out, None
    N = data["N"]
    out.append((is_int(N) and N == N_expected,
                "neville: N == %d (got %r)" % (N_expected, N)))
    if not (is_int(N) and N == N_expected):
        return out, None
    steps_raw = data["steps"]
    if not isinstance(steps_raw, list):
        out.append((False, "neville: steps is a list"))
        return out, None
    steps = []
    bad_shape = []
    bad_index = []
    neg = []
    for t, st in enumerate(steps_raw):
        if not (isinstance(st, list) and len(st) == 3 and is_int(st[0]) and is_int(st[1])):
            bad_shape.append(t)
            continue
        i, k, ms = st
        try:
            m = parse_rat(ms)
        except CertError as exc:
            bad_shape.append((t, str(exc)))
            continue
        if not (1 <= i <= N and 0 <= k <= N):
            bad_index.append((t, i, k))
        if m < 0:
            neg.append((t, i, k))
        steps.append((i, k, m))
    out.append((not bad_shape,
                "neville: %d steps, each [int i, int k, reduced 'p/q' with q>0]%s"
                % (len(steps_raw), "" if not bad_shape else " -- bad: %r" % bad_shape[:3])))
    out.append((not bad_index,
                "neville: every step has 1 <= i <= N and 0 <= k <= N%s"
                % ("" if not bad_index else " -- bad: %r" % bad_index[:3])))
    out.append((not neg,
                "neville: every multiplier m >= 0 (%d zero, %d positive)%s"
                % (sum(1 for s in steps if s[2] == 0), sum(1 for s in steps if s[2] > 0),
                   "" if not neg else " -- negative at %r" % neg[:3])))
    if bad_shape or bad_index:
        return out, None
    return out, steps


def neville_apply(steps, E, N):
    """Apply row_i <- row_i - m row_{i-1} in listed order to (E(n,k))_{0<=n,k<=N}."""
    A = [[Eval(E, n, k) for k in range(N + 1)] for n in range(N + 1)]
    for (i, _k, m) in steps:
        if m == 0:
            continue
        Ai = A[i]
        Ap = A[i - 1]
        for c in range(N + 1):
            x = Ap[c]
            if x != 0:
                Ai[c] = Ai[c] - m * x
    bad = []
    for r in range(N + 1):
        for c in range(N + 1):
            if A[r][c] != (1 if r == c else 0):
                bad.append((r, c))
    return bad


def neville_product(steps, N, leftmost_first=True):
    """P = F_1 F_2 ... F_T (leftmost_first) or F_T ... F_1, F_t = I + m_t e_{i_t,i_t-1}.
    Left-multiplying by F adds m * row(i-1) to row i, so F_1...F_T I applies F_T first."""
    A = [[1 if r == c else 0 for c in range(N + 1)] for r in range(N + 1)]
    seq = reversed(steps) if leftmost_first else iter(steps)
    for (i, _k, m) in seq:
        if m == 0:
            continue
        Ai = A[i]
        Ap = A[i - 1]
        for c in range(N + 1):
            x = Ap[c]
            if x != 0:
                Ai[c] = Ai[c] + m * x
    return A


def neville_verdict(data, E, N_expected=60, emit=None, reconstruct=False):
    res, steps = neville_validate(data, N_expected)
    if steps is not None and all(ok for ok, _ in res):
        bad = neville_apply(steps, E, N_expected)
        res.append((not bad, "neville: listed steps reduce the exact integer E_%d to I_%d%s"
                    % (N_expected, N_expected + 1,
                       "" if not bad else " -- %d wrong entries, first %r" % (len(bad), bad[:3]))))
        if reconstruct:
            target = [[Eval(E, n, k) for k in range(N_expected + 1)] for n in range(N_expected + 1)]
            P = neville_product(steps, N_expected, leftmost_first=True)
            res.append((P == target,
                        "neville: direct product F_1 F_2 ... F_T (F_t = I + m_t e_{i_t,i_t-1}, "
                        "step 1 leftmost) equals E_%d exactly" % N_expected))
            Q = neville_product(steps, N_expected, leftmost_first=False)
            print("NOTE neville: the opposite-order product F_T ... F_1 %s E_%d"
                  % ("also equals" if Q == target else "does NOT equal", N_expected), flush=True)
    else:
        res.append((False, "neville: elimination not run (validation failed)"))
    if emit:
        for ok, msg in res:
            emit(ok, msg)
    return all(ok for ok, _ in res), res


# ---------------------------------------------------------------- column-tail certificate

def winv(k):
    """Exact inverse of W = ((j+1)^i)_{0<=i,j<=k} by Gauss-Jordan over Fraction."""
    n = k + 1
    W = [[Fraction((j + 1) ** i) for j in range(n)] for i in range(n)]
    A = [W[i][:] + [Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    Winv = [row[n:] for row in A]
    prod_ok = all(sum(W[i][t] * Winv[t][j] for t in range(n)) == (1 if i == j else 0)
                  for i in range(n) for j in range(n))
    norm = max(sum(abs(x) for x in row) for row in Winv)
    return norm, prod_ok


def check_ii(k, n0):
    """(ii) rho < 1 at n0 for all i<=k, l<j<=k; and monotonicity preconditions."""
    ok_rho = True
    ok_mono = True
    worst = Fraction(0)
    for i in range(k + 1):
        N = n0 + i + 3
        for j in range(1, k + 1):
            for l in range(j):
                d = j - l
                if not (d >= 1 and N - d > 0):
                    ok_mono = False
                    continue
                lhs = (l + 1) * N
                rhs = (j + 1) * (N - d)
                if not lhs < rhs:
                    ok_rho = False
                rho = Fraction(lhs, rhs)
                if rho > worst:
                    worst = rho
    return ok_rho, ok_mono, worst


def lhs_iii(k, n0, c):
    """c * max_i sum_j (j+1)^i * sum_{l<j} C(n0+i+2, j-l) ((l+1)/(j+1))^(n0+i+1), exact."""
    best = Fraction(0)
    for i in range(k + 1):
        e = n0 + i + 1
        s = Fraction(0)
        for j in range(1, k + 1):
            num = 0
            for l in range(j):
                num += binom(n0 + i + 2, j - l) * (l + 1) ** e
            s += Fraction((j + 1) ** i * num, (j + 1) ** e)
        if s > best:
            best = s
    return c * best


_TAB = None  # Eulerian table used by worker processes (inherited via fork)


def _d_task(args):
    k, r = args
    M = [[Eval(_TAB, n, j) for j in range(k + 1)] for n in range(r - k, r + 1)]
    d = bareiss_det(M)
    return k, r, d > 0, d.bit_length() if d > 0 else 0


def finite_range(tasks, table, workers):
    """Return dict k -> list of r with D(r,k) <= 0, and the count of determinants."""
    global _TAB
    _TAB = table
    bad = {}
    results = None
    if workers > 1:
        try:
            import multiprocessing as mp
            ctx = mp.get_context("fork")
            with ctx.Pool(workers) as pool:
                results = list(pool.imap_unordered(_d_task, tasks, chunksize=4))
        except (ValueError, OSError, ImportError):
            results = None
    if results is None:
        results = [_d_task(t) for t in tasks]
    for k, r, pos, _bits in results:
        if not pos:
            bad.setdefault(k, []).append(r)
    return bad, len(results)


def tail_validate(data):
    """Structural validation of column_tail_K16.json. Returns (results, entries or None)."""
    out = []
    if not isinstance(data, dict) or set(data.keys()) != {"K", "entries"}:
        out.append((False, "tail: top-level keys are exactly {K, entries}"))
        return out, None
    K = data["K"]
    ents = data["entries"]
    ok = is_int(K) and K == 16 and isinstance(ents, list)
    out.append((ok, "tail: K == 16 and entries is a list (K=%r)" % (K,)))
    if not ok:
        return out, None
    parsed = {}
    problems = []
    for e in ents:
        if not isinstance(e, dict) or set(e.keys()) != {"k", "n0", "WinvNorm", "tailBoundApprox"}:
            problems.append("bad entry keys")
            continue
        k, n0 = e["k"], e["n0"]
        if not (is_int(k) and is_int(n0) and n0 >= 1):
            problems.append("bad k/n0 %r %r" % (k, n0))
            continue
        try:
            wn = parse_rat(e["WinvNorm"])
        except CertError as exc:
            problems.append(str(exc))
            continue
        ta = e["tailBoundApprox"]
        if isinstance(ta, bool) or not isinstance(ta, (int, Fraction)):
            problems.append("bad tailBoundApprox for k=%r" % (k,))
            continue
        if k in parsed:
            problems.append("duplicate k=%r" % (k,))
            continue
        parsed[k] = (n0, wn, Fraction(ta))
    if sorted(parsed) != list(range(1, K + 1)):
        problems.append("k values %r != 1..16" % (sorted(parsed),))
    out.append((not problems, "tail: entries are exactly k=1..16 with int n0>=1, 'p/q' WinvNorm, "
                "numeric tailBoundApprox%s" % ("" if not problems else " -- %r" % problems[:3])))
    if problems:
        return out, None
    return out, parsed


def tail_verdict(data, table, workers, emit=None, run_finite=True):
    res, ents = tail_validate(data)
    if ents is None:
        res.append((False, "tail: checks not run (validation failed)"))
        if emit:
            for ok, msg in res:
                emit(ok, msg)
        return False, res
    for ok, msg in res:
        if emit:
            emit(ok, msg)
    for k in sorted(ents):
        n0, wn, ta = ents[k]
        c, prod_ok = winv(k)
        r1 = (prod_ok and c.denominator == 1,
              "tail k=%2d: c_k = ||W^-1||_inf = %s recomputed exactly (W W^-1 = I: %s)"
              % (k, c, prod_ok))
        r2 = (c == wn, "tail k=%2d: stored WinvNorm %s equals recomputed c_k %s" % (k, wn, c))
        ok_rho, ok_mono, worst = check_ii(k, n0)
        r3 = (ok_rho, "tail k=%2d: (ii) rho < 1 at n0=%d for all i,l<j (max rho = %d/%d ~ 0.%s)"
              % (k, n0, worst.numerator, worst.denominator, dec(worst, 6)))
        r4 = (ok_mono, "tail k=%2d: rho decreasing in n: d=j-l>=1 and n0+i+3-d>0 for all triples"
              % k)
        lhs = lhs_iii(k, n0, c)
        r5 = (lhs < 1, "tail k=%2d: (iii) exact at n0=%d: LHS = %s < 1" % (k, n0, dec_str(lhs, 12)))
        tol = Fraction(1, 10 ** 9)
        r6 = (abs(lhs - ta) <= tol * (1 + abs(lhs)),
              "tail k=%2d: stored tailBoundApprox %s agrees with exact LHS to 1e-9"
              % (k, dec_str(ta, 12)))
        for ok, msg in (r1, r2, r3, r4, r5, r6):
            res.append((ok, msg))
            if emit:
                emit(ok, msg)
    if run_finite:
        tasks = [(k, r) for k in sorted(ents) for r in range(k, ents[k][0] + k)]
        tasks.sort(key=lambda t: -(t[0] + 1) ** 2 * t[1])  # big ones first for balance
        t0 = time.time()
        bad, cnt = finite_range(tasks, table, workers)
        for k in sorted(ents):
            n0 = ents[k][0]
            ok = k not in bad
            msg = ("tail k=%2d: D(r,k) = det E[r-k..r|0..k] > 0 exactly for all %d <= r <= %d (Bareiss)%s"
                   % (k, k, n0 + k - 1, "" if ok else " -- fails at r=%r" % sorted(bad[k])[:5]))
            res.append((ok, msg))
            if emit:
                emit(ok, msg)
        if emit:
            note("finite range: %d exact determinants in %ds" % (cnt, int(time.time() - t0)))
    return all(ok for ok, _ in res), res


def dec(x, digits):
    """digits after '0.' of a Fraction 0 <= x < 1 (display only, exact integer arithmetic)."""
    v = (x.numerator * 10 ** digits) // x.denominator
    return str(v).rjust(digits, "0")


def dec_str(x, digits):
    sign = "-" if x < 0 else ""
    x = abs(x)
    ip = x.numerator // x.denominator
    fp = ((x - ip).numerator * 10 ** digits) // (x - ip).denominator
    return "%s%d.%s" % (sign, ip, str(fp).rjust(digits, "0"))


# ---------------------------------------------------------------- main -------------------

def main(argv):
    cert_dir = DEFAULT_CERT_DIR
    workers = 2
    args = list(argv)
    if "--workers" in args:
        p = args.index("--workers")
        workers = int(args[p + 1])
        del args[p:p + 2]
    if args:
        cert_dir = args[0]
    t_start = time.time()
    print("verify.py: certificates in %s, workers=%d" % (cert_dir, workers), flush=True)

    # --- C0 conventions
    E61 = eulerian_table(61, 61)
    counts_ok = True
    for n in range(0, 7):
        cnt = [0] * (n + 1)
        for perm in itertools.permutations(range(n + 1)):
            des = sum(1 for t in range(n) if perm[t] > perm[t + 1])
            cnt[des] += 1
        if cnt != E61[n]:
            counts_ok = False
    report(counts_ok, "C0.1 recurrence equals brute-force descent counts of S_{n+1}, n=0..6")

    # --- load certificates
    try:
        nev = load_json(cert_dir + "/neville_N60.json")
        tail = load_json(cert_dir + "/column_tail_K16.json")
        report(True, "C0.0 both certificate files parse as strict JSON (no duplicate keys, no NaN)")
    except (CertError, ValueError, OSError) as exc:
        report(False, "C0.0 certificate parsing: %s" % exc)
        print("FAILED")
        return 1

    max_r = 0
    if isinstance(tail, dict) and isinstance(tail.get("entries"), list):
        for e in tail["entries"]:
            if isinstance(e, dict) and is_int(e.get("n0")) and is_int(e.get("k")):
                max_r = max(max_r, e["n0"] + e["k"] - 1)
    TAB = eulerian_table(max(max_r + 3, 61) + 1, 17)  # +3 rows for the tail spot check

    diag_ok = all(E61[n][n] == 1 and E61[n][0] == 1 for n in range(61)) and \
        all(TAB[n][0] == 1 for n in range(len(TAB))) and \
        all(TAB[n][k] == E61[n][k] for n in range(61) for k in range(min(n, 16) + 1))
    report(diag_ok, "C0.2 E(n,n)=1 and E(n,0)=1 on all computed rows; the two tables agree")

    cf_ok = all(closed_form(n, k) == E61[n][k] for n in range(61) for k in range(n + 1)) and \
        all(closed_form(n, k) == TAB[n][k] for n in range(len(TAB)) for k in range(min(n, 16) + 1))
    report(cf_ok, "C0.3 closed form sum_t (-1)^t C(n+2,t)(k+1-t)^(n+1) = E(n,k) for n<=60 all k, "
           "and n<=%d, k<=16" % (len(TAB) - 1))

    # --- Bareiss self-test
    st_ok = True
    for k in range(1, 7):
        for r in range(k, k + 25):
            M = [[Eval(TAB, n, j) for j in range(k + 1)] for n in range(r - k, r + 1)]
            if bareiss_det(M) != fraction_det(M):
                st_ok = False
    g = lcg(20261215)
    for size in range(1, 8):
        for _ in range(30):
            M = [[(next(g) % 21) - 10 for _ in range(size)] for _ in range(size)]
            if size >= 3 and next(g) % 3 == 0:
                M[1] = M[0][:]  # singular case
            if Fraction(bareiss_det(M)) != fraction_det(M):
                st_ok = False
    st_ok = st_ok and bareiss_det([[0, 1], [1, 0]]) == -1 and bareiss_det([[1, 2], [3, 4]]) == -2
    report(st_ok, "C0.4 Bareiss determinant agrees with Fraction Gaussian elimination "
           "(150 Eulerian minors, 210 pseudo-random matrices, sign cases)")

    # --- N: Neville certificate (Theorem B)
    t0 = time.time()
    okN, _ = neville_verdict(nev, E61, 60, emit=report, reconstruct=True)
    note("neville elimination time %ds" % int(time.time() - t0))
    if okN:
        note("Theorem B: E_60 = prod_t (I + m_t e_{i_t,i_t-1}) (step order), m_t >= 0; each factor "
             "has minors in {0,1,m_t}, Cauchy-Binet => E_60 TN; minors with rows <= 60 and a column "
             "> 60 vanish (VERIFIER.md N4-N5)")

    # --- T: column-tail certificate (Theorem A input)
    okT, _ = tail_verdict(tail, TAB, workers, emit=report)
    if isinstance(tail, dict) and isinstance(tail.get("entries"), list):
        spot_bad = []
        for e in tail["entries"]:
            if isinstance(e, dict) and is_int(e.get("n0")) and is_int(e.get("k")):
                k, n0 = e["k"], e["n0"]
                for r in range(n0 + k, n0 + k + 3):
                    M = [[Eval(TAB, n, j) for j in range(k + 1)] for n in range(r - k, r + 1)]
                    if not bareiss_det(M) > 0:
                        spot_bad.append((k, r))
        report(not spot_bad, "T sanity: D(r,k) > 0 also at the first three tail rows "
               "r = n0+k..n0+k+2 for every k (expected from the tail argument)%s"
               % ("" if not spot_bad else " -- %r" % spot_bad[:5]))
    if okT:
        note("D(r,0) = E(r,0) = 1 > 0 for all r (C0.2 and the recurrence), so D(r,k) > 0 for all "
             "0 <= k <= 16, r >= k: finite range above plus tail n=r-k >= n0 (VERIFIER.md T6)")

    # --- negative controls
    import copy

    def quiet(ok, msg):
        pass

    # NC1: perturb a middle multiplier
    bad1 = copy.deepcopy(nev)
    mid = len(bad1["steps"]) // 2
    m = parse_rat(bad1["steps"][mid][2]) + Fraction(1, 10 ** 6)
    bad1["steps"][mid][2] = "%d/%d" % (m.numerator, m.denominator)
    r1, res1 = neville_verdict(bad1, E61, 60, emit=None)
    report(not r1 and not res1[-1][0],
           "NC1 neville with step %d multiplier + 1/10^6 is rejected (final matrix != I)" % mid)

    # NC2: append a step with i = 0 (would wrap to row -1 in a naive checker)
    bad2 = copy.deepcopy(nev)
    bad2["steps"].append([0, 0, "1/1"])
    r2, _ = neville_verdict(bad2, E61, 60, emit=None)
    report(not r2, "NC2 neville with an extra step [0,0,'1/1'] is rejected (index range)")

    # NC3: negate a positive multiplier
    bad3 = copy.deepcopy(nev)
    pos = next(t for t, st in enumerate(bad3["steps"]) if parse_rat(st[2]) > 0)
    bad3["steps"][pos][2] = "-" + bad3["steps"][pos][2]
    r3, _ = neville_verdict(bad3, E61, 60, emit=None)
    report(not r3, "NC3 neville with step %d multiplier negated is rejected (m < 0)" % pos)

    # NC4: tail entry k=1 with n0 = 1 (and a wrong stored WinvNorm in a second copy)
    bad4 = copy.deepcopy(tail)
    for e in bad4["entries"]:
        if e["k"] == 1:
            e["n0"] = 1
    r4, res4 = tail_verdict(bad4, TAB, 1, emit=None, run_finite=False)
    iii_failed = any((not ok) and "(iii)" in msg and "k= 1" in msg for ok, msg in res4)
    report(not r4 and iii_failed, "NC4 tail with n0(k=1)=1 is rejected ((iii) LHS >= 1)")
    bad4b = copy.deepcopy(tail)
    for e in bad4b["entries"]:
        if e["k"] == 3:
            e["WinvNorm"] = "19/1"
    r4b, _ = tail_verdict(bad4b, TAB, 1, emit=None, run_finite=False)
    report(not r4b, "NC4b tail with WinvNorm(k=3) changed to 19/1 is rejected")

    # NC5: corrupted Eulerian table: E(2,1) := 1 makes D(2,1) = 0
    tab5 = [row[:] for row in TAB[:40]]
    tab5[2][1] = 1
    bad5, _ = finite_range([(1, r) for r in range(1, 30)], tab5, 1)
    report(1 in bad5 and 2 in bad5[1],
           "NC5 finite-range check on a table with E(2,1)=1 is rejected (D(2,1) = 0 not > 0)")

    print("total time %ds" % int(time.time() - t_start), flush=True)
    if FAILURES:
        print("FAILED (%d checks failed)" % len(FAILURES))
        return 1
    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
