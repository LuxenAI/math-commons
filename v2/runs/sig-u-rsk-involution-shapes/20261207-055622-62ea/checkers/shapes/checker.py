#!/usr/bin/env python3
"""
Independent checker for certificate "shapes" (C5/C6) of problem
sig-u-rsk-involution-shapes.  Run as:  python3 -I checker.py data.json

Checklist (derived from the problem statement and the stated data format only;
the author's reasoning was not seen and is not trusted):

  Data / format
   D1  The file is strict JSON: no floats, no NaN/Infinity, no duplicate keys,
       top-level keys exactly {n, shapes, total}; all numbers are ints (not bools).
   D2  n == 14.
   D3  Every entry has keys exactly {shape, conjugate, f}; shape is a partition
       of 14 (positive ints, weakly decreasing, sum 14).
   D4  Every shape has lambda_1 = 4, length 5 and exactly two odd parts in lambda'.
   D5  Every conjugate field equals the conjugate partition computed here.
   D6  Every f equals #SYT(lambda), computed two independent ways: the
       hook-length formula (exact integer division, remainder checked) and the
       branching recursion f(lambda) = sum over removable corners.
   D7  No shape is listed twice.
   D8  Completeness: the listed shapes are exactly the set of all lambda |- 14
       with lambda_1 = 4, l(lambda) = 5 and exactly two odd parts of lambda',
       enumerated here from scratch over all partitions of 14.
   D9  total == sum of the f values.

  Strongest precise claim the format supports (answer to (b)), from first principles
   B1  Brute force: generate every involution of [14] with exactly two fixed
       points (C(14,2) * 11!! = 945945 of them; each is re-checked to be an
       involution with exactly two fixed points), compute L(w) and D(w) of the
       word w(1)...w(14) directly, and count those with L = 4 and D = 5.
       total must equal this count.
   B2  Per shape: run Robinson-Schensted insertion on every involution found in
       B1; the number with insertion shape lambda must equal the listed f for
       every listed lambda, and no other shape may occur.
   B3  Internal consistency of the brute force (does not depend on the data):
       generator count = 945945 computed by formula; the 10395 perfect
       matchings of 12 points are distinct; for each hit, P == Q (RS symmetry for
       involutions), shape row 1 = L, number of rows = D (Schensted), number of
       odd columns = number of fixed points = 2; and the patience-sorting L/D
       agrees with an O(n^2) dynamic programme on every hit and on a
       deterministic sample of non-hits.

  Negative controls
   N1  Corrupted copies of the data (wrong f, wrong total, wrong conjugate,
       dropped shape, extra non-qualifying shape, duplicated shape, wrong n,
       float-valued f, duplicate JSON key) must each be rejected.

Exact integer / Fraction arithmetic only; standard library only.
"""

import sys
import json
import copy
from fractions import Fraction
from bisect import bisect_left
from itertools import combinations

N = 14
TARGET_L = 4
TARGET_D = 5
TARGET_FIX = 2

lines = []


def report(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + ": " + detail)
    return ok


# ---------------------------------------------------------------------------
# Strict JSON parsing
# ---------------------------------------------------------------------------

class StrictJSONError(Exception):
    pass


def _no_float(s):
    raise StrictJSONError("float literal not allowed: " + s)


def _no_const(s):
    raise StrictJSONError("non-finite constant not allowed: " + s)


def _pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise StrictJSONError("duplicate key: " + repr(k))
        d[k] = v
    return d


def strict_load(text):
    return json.loads(text, parse_float=_no_float, parse_constant=_no_const,
                      object_pairs_hook=_pairs)


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


# ---------------------------------------------------------------------------
# Partition combinatorics
# ---------------------------------------------------------------------------

def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for p in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - p, p):
            yield (p,) + rest


def conjugate(lam):
    if not lam:
        return ()
    return tuple(sum(1 for part in lam if part >= j) for j in range(1, lam[0] + 1))


def factorial(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def hook_f(lam):
    n = sum(lam)
    conj = conjugate(lam)
    prod = 1
    for i, row in enumerate(lam):
        for j in range(row):
            arm = row - j - 1
            leg = conj[j] - i - 1
            prod *= arm + leg + 1
    q = Fraction(factorial(n), prod)
    if q.denominator != 1:
        raise ValueError("hook formula not integral for " + repr(lam))
    return q.numerator


_branch_memo = {(): 1}


def branch_f(lam):
    lam = tuple(lam)
    if lam in _branch_memo:
        return _branch_memo[lam]
    total = 0
    for i in range(len(lam)):
        nxt = lam[i + 1] if i + 1 < len(lam) else 0
        if lam[i] > nxt:  # removable corner in row i
            mu = list(lam)
            mu[i] -= 1
            if mu[i] == 0:
                mu.pop()
            total += branch_f(tuple(mu))
    _branch_memo[lam] = total
    return total


def qualifies(lam):
    if not lam or lam[0] != TARGET_L or len(lam) != TARGET_D:
        return False
    return sum(1 for c in conjugate(lam) if c % 2 == 1) == TARGET_FIX


# ---------------------------------------------------------------------------
# Brute force over involutions
# ---------------------------------------------------------------------------

def perfect_matchings(elems):
    if not elems:
        yield ()
        return
    a = elems[0]
    for j in range(1, len(elems)):
        b = elems[j]
        rest = elems[1:j] + elems[j + 1:]
        for m in perfect_matchings(rest):
            yield ((a, b),) + m


def lis_len(word):
    tails = []
    for v in word:
        k = bisect_left(tails, v)
        if k == len(tails):
            tails.append(v)
        else:
            tails[k] = v
    return len(tails)


def lis_dp(word, sign):
    # O(n^2) longest strictly increasing (sign=+1) / decreasing (sign=-1)
    n = len(word)
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if sign * (word[j] - word[i]) < 0 and best[j] + 1 > best[i]:
                best[i] = best[j] + 1
    return max(best) if n else 0


def rs(word):
    P, Q = [], []
    for step, x in enumerate(word, 1):
        r = 0
        while True:
            if r == len(P):
                P.append([x])
                Q.append([step])
                break
            row = P[r]
            k = bisect_left(row, x)
            if k == len(row):
                row.append(x)
                Q[r].append(step)
                break
            x, row[k] = row[k], x
            r += 1
    return P, Q


def double_factorial_odd(m):
    r = 1
    while m > 1:
        r *= m
        m -= 2
    return r


def compute_truth():
    """Returns (truth dict, list of (name, ok, detail) internal checks)."""
    internal = []

    # Expected shape set, enumerated over all partitions of 14
    all_parts = list(partitions(N))
    expected = sorted((lam for lam in all_parts if qualifies(lam)), reverse=True)
    internal.append(("enumerate-partitions",
                     len(all_parts) == 135,
                     "p(14) = %d partitions enumerated (expected 135); %d satisfy "
                     "lambda1=4, l=5, two odd parts of lambda': %s"
                     % (len(all_parts), len(expected), expected)))

    # Brute force
    m12 = list(perfect_matchings(tuple(range(12))))
    distinct = len(set(frozenset(m) for m in m12)) == len(m12)
    internal.append(("matchings-12",
                     len(m12) == double_factorial_odd(11) and distinct,
                     "%d perfect matchings of 12 points, all distinct; 11!! = %d"
                     % (len(m12), double_factorial_odd(11))))

    expected_gen = (N * (N - 1) // 2) * double_factorial_odd(N - 3)
    generated = 0
    bad_inv = 0
    hits = []
    sample_ok = True
    sample_n = 0
    for (a, b) in combinations(range(1, N + 1), 2):
        rest = [x for x in range(1, N + 1) if x != a and x != b]
        for m in m12:
            w = [0] * (N + 1)
            w[a] = a
            w[b] = b
            for (i, j) in m:
                x = rest[i]
                y = rest[j]
                w[x] = y
                w[y] = x
            generated += 1
            fixed = 0
            for x in range(1, N + 1):
                if w[w[x]] != x:
                    bad_inv += 1
                    break
                if w[x] == x:
                    fixed += 1
            if fixed != TARGET_FIX:
                bad_inv += 1
            word = w[1:]
            L = lis_len(word)
            D = lis_len([-v for v in word])
            if generated % 97 == 0:
                sample_n += 1
                if lis_dp(word, 1) != L or lis_dp(word, -1) != D:
                    sample_ok = False
            if L == TARGET_L and D == TARGET_D:
                hits.append(tuple(word))

    internal.append(("generate-involutions",
                     generated == expected_gen and bad_inv == 0,
                     "generated %d involutions of [14] with exactly 2 fixed points "
                     "(formula C(14,2)*11!! = %d); defects found: %d"
                     % (generated, expected_gen, bad_inv)))
    internal.append(("LIS-crosscheck-sample",
                     sample_ok,
                     "patience-sorting L,D agree with O(n^2) DP on %d sampled involutions"
                     % sample_n))

    # RS on hits
    shape_count = {}
    dp_ok = True
    pq_ok = True
    schensted_ok = True
    oddcol_ok = True
    for word in hits:
        if lis_dp(word, 1) != TARGET_L or lis_dp(word, -1) != TARGET_D:
            dp_ok = False
        P, Q = rs(word)
        if P != Q:
            pq_ok = False
        lam = tuple(len(r) for r in P)
        if lam[0] != TARGET_L or len(lam) != TARGET_D:
            schensted_ok = False
        if sum(1 for c in conjugate(lam) if c % 2 == 1) != TARGET_FIX:
            oddcol_ok = False
        shape_count[lam] = shape_count.get(lam, 0) + 1

    internal.append(("hits-DP-crosscheck", dp_ok,
                     "all %d hits have L=4, D=5 by O(n^2) DP too" % len(hits)))
    internal.append(("hits-RS-P-equals-Q", pq_ok,
                     "RS insertion gives P == Q for every hit (involution symmetry)"))
    internal.append(("hits-Schensted", schensted_ok,
                     "RS shape of every hit has first row 4 and 5 rows"))
    internal.append(("hits-odd-columns", oddcol_ok,
                     "RS shape of every hit has exactly 2 odd columns (= fixed points)"))
    internal.append(("hits-shape-set", sorted(shape_count, reverse=True) == expected,
                     "RS shapes occurring among hits: %s"
                     % {k: shape_count[k] for k in sorted(shape_count, reverse=True)}))

    truth = {
        "expected_shapes": expected,
        "brute_total": len(hits),
        "brute_shape_count": shape_count,
    }
    return truth, internal


# ---------------------------------------------------------------------------
# Validation of a (parsed) certificate against the truth
# ---------------------------------------------------------------------------

def validate(obj, truth):
    res = []

    def add(name, ok, detail):
        res.append((name, bool(ok), detail))

    # D1 structural
    if not isinstance(obj, dict) or set(obj.keys()) != {"n", "shapes", "total"}:
        add("D1-top-level-keys", False,
            "top-level must be an object with keys exactly n, shapes, total; got %r"
            % (sorted(obj.keys()) if isinstance(obj, dict) else type(obj).__name__))
        return res
    add("D1-top-level-keys", True, "keys exactly {n, shapes, total}")

    n = obj["n"]
    add("D2-n", is_int(n) and n == N, "n = %r (expected 14)" % (n,))

    shapes = obj["shapes"]
    if not isinstance(shapes, list):
        add("D3-shapes-list", False, "shapes is not a list")
        return res

    parsed = []
    struct_ok = True
    struct_msgs = []
    for idx, e in enumerate(shapes):
        if not isinstance(e, dict) or set(e.keys()) != {"shape", "conjugate", "f"}:
            struct_ok = False
            struct_msgs.append("entry %d: keys must be exactly shape, conjugate, f" % idx)
            continue
        s, c, f = e["shape"], e["conjugate"], e["f"]
        if not (isinstance(s, list) and all(is_int(x) for x in s)):
            struct_ok = False
            struct_msgs.append("entry %d: shape not a list of ints" % idx)
            continue
        if not (isinstance(c, list) and all(is_int(x) for x in c)):
            struct_ok = False
            struct_msgs.append("entry %d: conjugate not a list of ints" % idx)
            continue
        if not is_int(f):
            struct_ok = False
            struct_msgs.append("entry %d: f not an int" % idx)
            continue
        lam = tuple(s)
        if (not lam or any(x <= 0 for x in lam)
                or any(lam[i] < lam[i + 1] for i in range(len(lam) - 1))
                or sum(lam) != N):
            struct_ok = False
            struct_msgs.append("entry %d: %r is not a partition of 14" % (idx, lam))
            continue
        parsed.append((idx, lam, tuple(c), f))
    add("D3-entries-are-partitions-of-14", struct_ok and len(parsed) == len(shapes),
        "%d entries, all well-formed partitions of 14" % len(shapes)
        if struct_ok else "; ".join(struct_msgs))

    # D4
    bad = [lam for (_, lam, _, _) in parsed if not qualifies(lam)]
    add("D4-each-shape-qualifies", not bad and parsed,
        "every listed shape has lambda1=4, l=5, exactly two odd parts in lambda'"
        if not bad else "non-qualifying shapes: %r" % bad)

    # D5
    badc = [(lam, c, conjugate(lam)) for (_, lam, c, _) in parsed if c != conjugate(lam)]
    add("D5-conjugates", not badc,
        "all conjugates correct: %s" % [(lam, conjugate(lam)) for (_, lam, _, _) in parsed]
        if not badc else "wrong conjugates (given, computed): %r" % badc)

    # D6
    badf = []
    fdesc = []
    for (_, lam, _, f) in parsed:
        h = hook_f(lam)
        b = branch_f(lam)
        fdesc.append("%s:%d" % (lam, h))
        if not (f == h == b):
            badf.append((lam, f, h, b))
    add("D6-f-values", not badf,
        "f = #SYT by hook formula and branching rule: " + ", ".join(fdesc)
        if not badf else "wrong f (given, hook, branching): %r" % badf)

    # D7
    lams = [lam for (_, lam, _, _) in parsed]
    add("D7-no-duplicates", len(set(lams)) == len(lams),
        "%d distinct shapes" % len(set(lams)))

    # D8
    exp = set(truth["expected_shapes"])
    got = set(lams)
    add("D8-complete-shape-set", got == exp and struct_ok,
        "listed set equals the %d qualifying partitions of 14" % len(exp)
        if got == exp else "missing %r, extra %r" % (sorted(exp - got), sorted(got - exp)))

    # D9
    total = obj["total"]
    s = sum(f for (_, _, _, f) in parsed)
    add("D9-total-is-sum", is_int(total) and total == s and struct_ok,
        "total %r vs sum of f %d" % (total, s))

    # B1
    add("B1-total-equals-brute-force", is_int(total) and total == truth["brute_total"],
        "total %r vs brute-force count of involutions of [14] with 2 fixed points, "
        "L=4, D=5: %d" % (total, truth["brute_total"]))

    # B2
    sc = truth["brute_shape_count"]
    badb = [(lam, f, sc.get(lam, 0)) for (_, lam, _, f) in parsed if sc.get(lam, 0) != f]
    unlisted = sorted(set(sc) - got)
    add("B2-per-shape-brute-force", not badb and not unlisted,
        "each f equals the number of brute-force hits with RS shape lambda"
        if not badb and not unlisted
        else "mismatch (shape, f, brute): %r; unlisted shapes with hits: %r"
        % (badb, unlisted))

    return res


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        sys.exit(2)

    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        raw = fh.read()

    all_ok = True
    try:
        obj = strict_load(raw)
        all_ok &= report("D1-strict-json", True,
                         "parsed with no floats, no NaN/Infinity, no duplicate keys")
    except (StrictJSONError, ValueError) as e:
        report("D1-strict-json", False, str(e))
        print(json.dumps({"ok": False, "checked": "data failed strict JSON parsing"}))
        sys.exit(1)

    truth, internal = compute_truth()
    for name, ok, detail in internal:
        all_ok &= report("B3-" + name, ok, detail)

    for name, ok, detail in validate(obj, truth):
        all_ok &= report(name, ok, detail)

    # N1 negative controls
    def corrupt(fn):
        c = copy.deepcopy(obj)
        fn(c)
        return c

    controls = []
    if isinstance(obj, dict) and isinstance(obj.get("shapes"), list) and obj["shapes"]:
        controls = [
            ("f+1 on first shape", corrupt(lambda c: c["shapes"][0].__setitem__(
                "f", c["shapes"][0]["f"] + 1))),
            ("f+1 and total+1 (consistent sum)", corrupt(lambda c: (
                c["shapes"][0].__setitem__("f", c["shapes"][0]["f"] + 1),
                c.__setitem__("total", c["total"] + 1)))),
            ("total-1", corrupt(lambda c: c.__setitem__("total", c["total"] - 1))),
            ("wrong conjugate", corrupt(lambda c: c["shapes"][0].__setitem__(
                "conjugate", list(reversed(c["shapes"][0]["conjugate"]))))),
            ("dropped last shape, total adjusted", corrupt(lambda c: (
                c.__setitem__("total", c["total"] - c["shapes"][-1]["f"]),
                c["shapes"].pop()))),
            ("extra shape (4,4,3,3) with only 4 rows", corrupt(lambda c: (
                c["shapes"].append({"shape": [4, 4, 3, 3], "conjugate": [4, 4, 4, 2],
                                    "f": hook_f((4, 4, 3, 3))}),
                c.__setitem__("total", c["total"] + hook_f((4, 4, 3, 3)))))),
            ("extra shape (4,4,4,1,1) with four odd columns", corrupt(lambda c: (
                c["shapes"].append({"shape": [4, 4, 4, 1, 1], "conjugate": [5, 3, 3, 3],
                                    "f": hook_f((4, 4, 4, 1, 1))}),
                c.__setitem__("total", c["total"] + hook_f((4, 4, 4, 1, 1)))))),
            ("duplicated first shape", corrupt(lambda c: (
                c["shapes"].append(copy.deepcopy(c["shapes"][0])),
                c.__setitem__("total", c["total"] + c["shapes"][0]["f"])))),
            ("n = 15", corrupt(lambda c: c.__setitem__("n", 15))),
            ("bool f", corrupt(lambda c: c["shapes"][0].__setitem__("f", True))),
        ]
    rejected = 0
    for label, bad in controls:
        r = validate(bad, truth)
        if not all(ok for (_, ok, _) in r):
            rejected += 1
        else:
            report("N1-control", False, "corruption NOT rejected: " + label)
    # raw-text controls (strict parser)
    raw_controls = [
        ("float f", raw.replace(str(obj["shapes"][0]["f"]) if controls else "14",
                                (str(obj["shapes"][0]["f"]) + ".0") if controls else "14.0", 1)),
        ("duplicate key", raw.replace('"n": 14', '"n": 14, "n": 14', 1)
         if '"n": 14' in raw else '{"n": 14, "n": 14}'),
    ]
    for label, text in raw_controls:
        try:
            bad = strict_load(text)
            r = validate(bad, truth)
            if not all(ok for (_, ok, _) in r):
                rejected += 1
            else:
                report("N1-control", False, "corruption NOT rejected: " + label)
        except (StrictJSONError, ValueError):
            rejected += 1
    n_controls = len(controls) + len(raw_controls)
    all_ok &= report("N1-negative-controls", rejected == n_controls and len(controls) > 0,
                     "%d of %d corrupted copies rejected" % (rejected, n_controls))

    if all_ok:
        print("VERIFIED")
        checked = ("shape list equals exactly the %d partitions of 14 with lambda1=4, l=5 and "
                   "two odd parts in lambda' %s; conjugates correct; each f = #SYT by hook "
                   "formula and branching rule; total %d = sum of f = brute-force count of "
                   "involutions of [14] with exactly 2 fixed points, L=4, D=5 (all 945945 "
                   "such involutions enumerated); per-shape counts match RS insertion; "
                   "%d corrupted copies rejected"
                   % (len(truth["expected_shapes"]),
                      [list(l) for l in truth["expected_shapes"]],
                      obj["total"], n_controls))
    else:
        checked = "one or more checks failed; see FAIL lines"
    print(json.dumps({"ok": bool(all_ok), "checked": checked}))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # fail closed, keep the JSON-last-line contract
        print("FAIL exception: %s: %s" % (type(exc).__name__, exc))
        print(json.dumps({"ok": False, "checked": "checker raised an exception; rejected"}))
        sys.exit(1)
