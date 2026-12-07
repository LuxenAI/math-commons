#!/usr/bin/env python3
"""Independent checker for certificate "deficient-pairs" (problem sig-u-kneser-z60-deficient, part (b)).

Usage:  python3 -I checker.py data.json

Statement (from the problem): in Z/60Z let mu(r,s) = min |A+B| over |A|=r, |B|=s.
An ordered pair (r,s), 1 <= r,s <= 60, is deficient if mu(r,s) < min(60, r+s-1).
Part (b) asks for the number of deficient pairs.

Claim checked (the author's one-line claim is only "C", so this checks the strongest
precise statement supported by the author's data-format description):
  * exactly 1581 ordered pairs are deficient;
  * the deficient pairs are exactly the (r,s) listed in `pairs`, each listed once;
  * each listed entry gives explicit A, B with |A|=r, |B|=s, |A+B| = mu < min(60, r+s-1);
  * each listed mu is the exact value mu(r,s);
  * every unlisted pair satisfies min_{d|60} d(ceil(r/d)+ceil(s/d)-1) = min(60, r+s-1).

Checklist (derived from the statement and claim, not from the generator):
  C1  top-level shape: {N, count, pairs}; N = 60; count and N are integers; pairs is a list.
  C2  every entry has exactly keys r,s,mu,cd_bound,d,A,B; all integers; 1<=r,s<=60;
      A, B are lists of distinct residues in [0,59] with len(A)=r and len(B)=s.
  C3  no (r,s) is listed twice, and len(pairs) = count.
  C4  |A+B| (recomputed over all a in A, b in B, mod 60) equals mu for every entry.
  C5  cd_bound = min(60, r+s-1) and mu < cd_bound. Since mu(r,s) <= |A+B|, each listed pair
      is deficient. (Upper bound: from the explicit construction only.)
  C6  instance-level consistency with Kneser: H = Stab(A+B) is nontrivial and
      |A+B| >= |A+H| + |B+H| - |H| holds for every listed construction.
  C7  the field d divides 60 and d(ceil(r/d)+ceil(s/d)-1) = mu.
  C8  mu = K(r,s) := min_{d|60} d(ceil(r/d)+ceil(s/d)-1) for every entry. Kneser's theorem
      (|A+B| >= |A+H|+|B+H|-|H|, H = Stab(A+B), |H| divides 60, |A+H| >= |H| ceil(r/|H|))
      gives mu(r,s) >= K(r,s), so with C4 the listed mu is exactly mu(r,s).
  C9  over all 3600 pairs, K(r,s) <= min(60, r+s-1), and the set {(r,s): K < min(60,r+s-1)}
      equals the listed set. For unlisted pairs K = min(60, r+s-1), so by Kneser they are
      not deficient. (Lower bound: relies on the cited Kneser theorem.)
  C10 the number of deficient pairs equals `count` and equals the claimed 1581.
  C11 elementary cross-check independent of Kneser: no listed pair has r+s >= 61
      (pigeonhole: A meets x-B for every x, so A+B = Z/60Z) or min(r,s) = 1
      (|A+B| = max(r,s) = r+s-1).
  T1  formula sanity check: for every n in 1..12 and every 1<=r,s<=n, the exhaustively
      computed minimum of |A+B| in Z/nZ equals min_{d|n} d(ceil(r/d)+ceil(s/d)-1), using the
      same functions that are applied to n = 60.
  NEG negative controls: several corrupted copies of the data must each be rejected by
      the data checks C1-C11.

Arithmetic: Python int only (no floats, no math module). JSON floats, NaN/Infinity,
booleans and duplicate keys are rejected.
"""

import json
import sys

N = 60
CLAIMED_COUNT = 1581
ENTRY_KEYS = {"r", "s", "mu", "cd_bound", "d", "A", "B"}
TOP_KEYS = {"N", "count", "pairs"}


# ---------------------------------------------------------------- arithmetic helpers

def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def ceil_div(a, b):
    return -((-a) // b)


def f_d(d, r, s):
    return d * (ceil_div(r, d) + ceil_div(s, d) - 1)


def kneser_min(n, r, s, divs=None):
    if divs is None:
        divs = divisors(n)
    return min(f_d(d, r, s) for d in divs)


def cd_bound(n, r, s):
    return min(n, r + s - 1)


def is_int(x):
    return type(x) is int  # excludes bool


# ---------------------------------------------------------------- strict JSON loading

class BadJSON(Exception):
    pass


def _no_dup(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise BadJSON("duplicate key in object")
    return dict(pairs)


def _bad_float(s):
    raise BadJSON("non-integer number %r" % s)


def _bad_const(s):
    raise BadJSON("non-finite constant %r" % s)


def load_strict(text):
    return json.loads(text, object_pairs_hook=_no_dup,
                      parse_float=_bad_float, parse_constant=_bad_const)


# ---------------------------------------------------------------- data checks

def verify_data(data):
    """Return a list of (check_id, ok, message) for checks C1..C11."""
    results = []
    order = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11"]

    def add(cid, ok, msg):
        results.append((cid, bool(ok), msg))

    def fail_rest(reason):
        done = {c for c, _, _ in results}
        for c in order:
            if c not in done:
                add(c, False, "not run: " + reason)
        return results

    # C1
    ok1 = (isinstance(data, dict) and set(data.keys()) == TOP_KEYS
           and is_int(data.get("N")) and data.get("N") == N
           and is_int(data.get("count")) and isinstance(data.get("pairs"), list))
    add("C1", ok1, "top-level {N,count,pairs}, N=60, integer count, list of pairs"
        if ok1 else "top-level shape wrong")
    if not ok1:
        return fail_rest("C1 failed")
    count = data["count"]
    pairs = data["pairs"]

    # C2
    bad2 = []
    for i, e in enumerate(pairs):
        if not isinstance(e, dict) or set(e.keys()) != ENTRY_KEYS:
            bad2.append((i, "keys"))
            continue
        if not all(is_int(e[k]) for k in ("r", "s", "mu", "cd_bound", "d")):
            bad2.append((i, "non-integer scalar"))
            continue
        r, s = e["r"], e["s"]
        if not (1 <= r <= N and 1 <= s <= N):
            bad2.append((i, "r,s out of range"))
            continue
        okAB = True
        for name, L, size in (("A", e["A"], r), ("B", e["B"], s)):
            if not isinstance(L, list) or not all(is_int(x) for x in L):
                bad2.append((i, name + " not an integer list"))
                okAB = False
                break
            if not all(0 <= x < N for x in L):
                bad2.append((i, name + " residue out of [0,59]"))
                okAB = False
                break
            if len(set(L)) != len(L):
                bad2.append((i, name + " has repeated residues"))
                okAB = False
                break
            if len(L) != size:
                bad2.append((i, "|%s| != %s" % (name, "r" if name == "A" else "s")))
                okAB = False
                break
    add("C2", not bad2, "%d entries: integer fields, 1<=r,s<=60, A,B distinct residues with |A|=r, |B|=s"
        % len(pairs) if not bad2 else "schema failures: %r" % bad2[:5])
    if bad2:
        return fail_rest("C2 failed")

    # C3
    listed = [(e["r"], e["s"]) for e in pairs]
    listed_set = set(listed)
    ok3 = len(listed_set) == len(listed) and len(pairs) == count
    add("C3", ok3, "%d distinct (r,s), len(pairs)=count=%d" % (len(listed_set), count)
        if ok3 else "duplicates=%d, len(pairs)=%d, count=%d"
        % (len(listed) - len(listed_set), len(pairs), count))

    # C4, C5, C6, C7, C8
    divs60 = divisors(N)
    full = (1 << N) - 1

    def rot(mask, k):
        k %= N
        return ((mask << k) | (mask >> (N - k))) & full if k else mask

    bad4, bad5, bad6, bad7, bad8 = [], [], [], [], []
    for i, e in enumerate(pairs):
        r, s, mu, cdb, d = e["r"], e["s"], e["mu"], e["cd_bound"], e["d"]
        A, B = e["A"], e["B"]
        S = set()
        for a in A:
            for b in B:
                S.add((a + b) % N)
        size = len(S)
        if size != mu:
            bad4.append((r, s, size, mu))
        if not (cdb == cd_bound(N, r, s) and size < cdb):
            bad5.append((r, s, size, cdb))
        # C6: stabilizer of A+B and Kneser inequality on this instance
        Smask = 0
        for x in S:
            Smask |= 1 << x
        H = [h for h in range(N) if rot(Smask, h) == Smask]
        AH = {(a + h) % N for a in A for h in H}
        BH = {(b + h) % N for b in B for h in H}
        if not (len(H) > 1 and size >= len(AH) + len(BH) - len(H)):
            bad6.append((r, s, len(H)))
        # C7
        if not (d >= 1 and N % d == 0 and f_d(d, r, s) == mu):
            bad7.append((r, s, d, mu))
        # C8
        K = kneser_min(N, r, s, divs60)
        if mu != K or size != K:
            bad8.append((r, s, mu, K))
    add("C4", not bad4, "|A+B| recomputed = mu for all %d entries" % len(pairs)
        if not bad4 else "%d sumset mismatches, e.g. (r,s,|A+B|,mu)=%r" % (len(bad4), bad4[:3]))
    add("C5", not bad5, "cd_bound=min(60,r+s-1) and |A+B|<cd_bound for all entries (each listed pair deficient)"
        if not bad5 else "%d entries not deficient / wrong cd_bound, e.g. %r" % (len(bad5), bad5[:3]))
    add("C6", not bad6, "Stab(A+B) nontrivial and |A+B|>=|A+H|+|B+H|-|H| for all entries"
        if not bad6 else "%d Kneser-instance failures, e.g. %r" % (len(bad6), bad6[:3]))
    add("C7", not bad7, "field d divides 60 and d(ceil(r/d)+ceil(s/d)-1)=mu for all entries"
        if not bad7 else "%d bad d fields, e.g. (r,s,d,mu)=%r" % (len(bad7), bad7[:3]))
    add("C8", not bad8, "mu = min_{d|60} d(ceil(r/d)+ceil(s/d)-1) for all entries (mu exact by Kneser)"
        if not bad8 else "%d entries with mu != Kneser value, e.g. (r,s,mu,K)=%r" % (len(bad8), bad8[:3]))

    # C9
    deficient_K = set()
    bad9 = []
    for r in range(1, N + 1):
        for s in range(1, N + 1):
            K = kneser_min(N, r, s, divs60)
            c = cd_bound(N, r, s)
            if K > c:
                bad9.append(("K>cd", r, s))
            if K < c:
                deficient_K.add((r, s))
    missing = sorted(deficient_K - listed_set)
    extra = sorted(listed_set - deficient_K)
    ok9 = not bad9 and not missing and not extra
    add("C9", ok9, "all 3600 pairs: K<=cd; {K<cd} equals listed set; unlisted pairs have K=cd (non-deficient by Kneser)"
        if ok9 else "K>cd:%r missing:%d %r extra:%d %r"
        % (bad9[:3], len(missing), missing[:5], len(extra), extra[:5]))

    # C10
    n_def = len(deficient_K)
    ok10 = n_def == count == CLAIMED_COUNT
    add("C10", ok10, "number of deficient pairs = %d = count = claimed %d" % (n_def, CLAIMED_COUNT)
        if ok10 else "deficient=%d count=%d claimed=%d" % (n_def, count, CLAIMED_COUNT))

    # C11
    bad11 = [(r, s) for (r, s) in listed_set if r + s >= N + 1 or min(r, s) == 1]
    bad11k = [(r, s) for (r, s) in deficient_K if r + s >= N + 1 or min(r, s) == 1]
    ok11 = not bad11 and not bad11k
    add("C11", ok11, "no listed/formula-deficient pair has r+s>=61 or min(r,s)=1 (elementary non-deficient cases)"
        if ok11 else "elementary contradictions: listed %r formula %r" % (bad11[:5], bad11k[:5]))

    results.sort(key=lambda t: order.index(t[0]))
    return results


# ---------------------------------------------------------------- formula sanity check (small n)

def brute_mu_table(n):
    """best[r][s] = min |A+B| over A,B in Z/nZ with |A|=r, |B|=s (exhaustive)."""
    full = (1 << n) - 1
    size = 1 << n
    pc = [0] * size
    low = [0] * size
    for m in range(1, size):
        pc[m] = pc[m >> 1] + (m & 1)
        low[m] = (m & -m).bit_length() - 1
    INF = n + 1
    best = [[INF] * (n + 1) for _ in range(n + 1)]  # best[s][r]
    S = [0] * size
    # By translation invariance, B may be assumed to contain 0.
    for B in range(1, size, 2):
        rots = [((B << k) | (B >> (n - k))) & full for k in range(n)]
        row = best[pc[B]]
        for Am in range(1, size):
            v = S[Am & (Am - 1)] | rots[low[Am]]
            S[Am] = v
            c = pc[v]
            r = pc[Am]
            if c < row[r]:
                row[r] = c
    return [[best[s][r] for s in range(n + 1)] for r in range(n + 1)]


def theory_check(max_n=12):
    bad = []
    for n in range(1, max_n + 1):
        tab = brute_mu_table(n)
        divs = divisors(n)
        for r in range(1, n + 1):
            for s in range(1, n + 1):
                if tab[r][s] != kneser_min(n, r, s, divs):
                    bad.append((n, r, s, tab[r][s], kneser_min(n, r, s, divs)))
    return bad


# ---------------------------------------------------------------- negative controls

def corrupted_copies(text):
    out = []

    def fresh():
        return load_strict(text)

    d = fresh()
    e = d["pairs"][0]
    # change one element of A so that |A+B| no longer equals mu
    A = e["A"]
    for cand in range(N):
        if cand in A:
            continue
        A2 = A[:-1] + [cand]
        S = {(a + b) % N for a in A2 for b in e["B"]}
        if len(S) != e["mu"]:
            e["A"] = A2
            break
    out.append(("NEG1 one residue of A altered (sumset size changes)", d))

    d = fresh()
    d["pairs"].pop(len(d["pairs"]) // 2)
    d["count"] -= 1
    out.append(("NEG2 one deficient pair deleted, count decremented", d))

    d = fresh()
    d["count"] += 1
    out.append(("NEG3 count increased by one", d))

    d = fresh()
    e = next(x for x in d["pairs"] if x["r"] >= 3)
    e["A"][1] = e["A"][0]
    out.append(("NEG4 repeated residue in A", d))

    d = fresh()
    # (2,7) is not deficient: min_{d|60} d(ceil(2/d)+ceil(7/d)-1) = 8 = min(60, 2+7-1)
    d["pairs"].append({"r": 2, "s": 7, "mu": 7, "cd_bound": 8, "d": 1,
                       "A": [0, 1], "B": [0, 1, 2, 3, 4, 5, 6]})
    d["count"] += 1
    out.append(("NEG5 non-deficient pair (2,7) added with false mu", d))

    d = fresh()
    e = d["pairs"][-1]
    e["mu"] -= 1
    out.append(("NEG6 one mu lowered by one", d))

    d = fresh()
    e = d["pairs"][3]
    e["A"] = sorted(e["A"])
    e["A"][-1] = e["A"][-1] + N  # residue written outside [0,59]
    out.append(("NEG7 residue written outside [0,59]", d))

    bad_texts = [
        ("NEG8 float value for r", text.replace('"r": 2,', '"r": 2.0,', 1)),
    ]
    return out, bad_texts


# ---------------------------------------------------------------- main

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data.json"
    all_ok = True
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()

    try:
        data = load_strict(text)
        print("[PASS] C0 strict JSON parse (integers only, no duplicate keys)")
    except (BadJSON, ValueError) as ex:
        print("[FAIL] C0 strict JSON parse: %s" % ex)
        print(json.dumps({"ok": False, "checked": "data failed strict JSON parsing"}))
        sys.exit(1)

    for cid, ok, msg in verify_data(data):
        all_ok &= ok
        print("[%s] %s %s" % ("PASS" if ok else "FAIL", cid, msg))

    bad = theory_check(12)
    okT = not bad
    all_ok &= okT
    print("[%s] T1 %s" % ("PASS" if okT else "FAIL",
                          "exhaustive min|A+B| in Z/nZ equals min_{d|n} d(ceil(r/d)+ceil(s/d)-1) for all n<=12, all r,s"
                          if okT else "formula mismatches: %r" % bad[:5]))

    copies, bad_texts = corrupted_copies(text)
    for label, d in copies:
        res = verify_data(d)
        failed = [c for c, ok, _ in res if not ok]
        rejected = bool(failed)
        all_ok &= rejected
        print("[%s] %s: %s" % ("PASS" if rejected else "FAIL", label,
                               "rejected (failed %s)" % ",".join(failed) if rejected else "NOT rejected"))
    for label, t in bad_texts:
        if t == text:
            rejected, how = False, "control not constructed (text unchanged)"
        else:
            try:
                d = load_strict(t)
                res = verify_data(d)
                failed = [c for c, ok, _ in res if not ok]
                rejected = bool(failed)
                how = "rejected (failed %s)" % ",".join(failed) if failed else "NOT rejected"
            except (BadJSON, ValueError) as ex:
                rejected, how = True, "rejected at strict parse (%s)" % ex
        all_ok &= rejected
        print("[%s] %s: %s" % ("PASS" if rejected else "FAIL", label, how))

    checked = ("Z/60Z: all %d listed (r,s) have explicit A,B with |A|=r,|B|=s and recomputed |A+B|=mu<min(60,r+s-1) "
               "(deficient); mu equals min_{d|60} d(ceil(r/d)+ceil(s/d)-1), hence exact by Kneser's theorem; "
               "over all 3600 pairs the formula-deficient set equals the listed set, so by Kneser's lower bound "
               "the number of deficient pairs is %d; formula confirmed exhaustively for n<=12; "
               "8 corrupted copies rejected" % (len(data.get("pairs", [])) if isinstance(data, dict) else 0,
                                                CLAIMED_COUNT))
    if all_ok:
        print("VERIFIED")
        print(json.dumps({"ok": True, "checked": checked}))
        sys.exit(0)
    print("NOT VERIFIED")
    print(json.dumps({"ok": False, "checked": "one or more checks failed; see lines above"}))
    sys.exit(1)


if __name__ == "__main__":
    main()
