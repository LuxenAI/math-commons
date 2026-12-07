#!/usr/bin/env python3
"""Independent checker for certificate "prefix" of fc-erdos-473 (Erdos Problem 473).

Statement: is there a permutation a_1, a_2, ... of the positive integers such
that a_k + a_{k+1} is always prime?

Strongest precise claim supported by the declared data format (checked here):
  The data is a finite sequence a_1..a_n (n = 4586, max 75699) of pairwise
  distinct positive integers with every adjacent sum a_k + a_{k+1} prime, and
  {1, ..., 2000} is contained in the sequence.

This is a finite partial permutation, evidence for "yes" but not a proof of
the infinite statement.

Exact integer arithmetic only. Standard library only (json, sys).
Usage: python3 -I checker.py data.json
"""

import json
import sys

DECLARED_N = 4586
DECLARED_MAX = 75699
COVER_UPTO = 2000


class ParseError(Exception):
    pass


def _reject_float(s):
    raise ParseError("float literal not allowed: %r" % s)


def _reject_constant(s):
    raise ParseError("non-finite constant not allowed: %r" % s)


def _no_dup_keys(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise ParseError("duplicate key %r" % k)
        seen[k] = v
    return seen


def strict_parse(text):
    obj = json.loads(
        text,
        parse_float=_reject_float,
        parse_constant=_reject_constant,
        object_pairs_hook=_no_dup_keys,
    )
    if not isinstance(obj, dict):
        raise ParseError("top level is not an object")
    if set(obj.keys()) != {"sequence"}:
        raise ParseError("top-level keys must be exactly {'sequence'}, got %r" % sorted(obj.keys()))
    seq = obj["sequence"]
    if not isinstance(seq, list):
        raise ParseError("'sequence' is not a list")
    for i, x in enumerate(seq):
        if type(x) is not int:  # excludes bool, float, str, None, ...
            raise ParseError("entry %d is not an int: %r" % (i + 1, x))
    return seq


def sieve(limit):
    """is_prime[0..limit] via Eratosthenes, integers only."""
    if limit < 1:
        return [False] * (limit + 1 if limit >= 0 else 0)
    is_p = [True] * (limit + 1)
    is_p[0] = False
    is_p[1] = False
    p = 2
    while p * p <= limit:
        if is_p[p]:
            m = p * p
            while m <= limit:
                is_p[m] = False
                m += p
        p += 1
    return is_p


def is_prime_trial(s):
    """Independent primality test by trial division (integers only)."""
    if s < 2:
        return False
    if s % 2 == 0:
        return s == 2
    d = 3
    while d * d <= s:
        if s % d == 0:
            return False
        d += 2
    return True


def run_checks(text, check_declared=True):
    """Return list of (name, passed, detail). Never raises on bad data."""
    results = []

    # 1. strict parse
    try:
        seq = strict_parse(text)
    except (ParseError, ValueError) as e:
        results.append(("strict-parse", False, str(e)))
        return results
    results.append(("strict-parse", True,
                    "object {'sequence': list of %d ints}, no floats/NaN/dup keys" % len(seq)))
    n = len(seq)

    if n == 0:
        results.append(("nonempty", False, "sequence is empty"))
        return results

    # 2. declared shape
    if check_declared:
        mx = max(seq)
        ok = (n == DECLARED_N and mx == DECLARED_MAX)
        results.append(("declared-shape", ok,
                        "n=%d (declared %d), max=%d (declared %d)" % (n, DECLARED_N, mx, DECLARED_MAX)))

    # 3. positivity
    bad = [(i + 1, x) for i, x in enumerate(seq) if x < 1]
    results.append(("positivity", not bad,
                    "all %d entries >= 1" % n if not bad else "non-positive entries (pos,val) e.g. %r" % bad[:5]))

    # 4. distinctness (two ways)
    set_ok = len(set(seq)) == n
    srt = sorted(seq)
    dups = [srt[i] for i in range(1, n) if srt[i] == srt[i - 1]]
    dist_ok = set_ok and not dups
    results.append(("distinctness", dist_ok,
                    "all %d entries pairwise distinct" % n if dist_ok else "repeated values e.g. %r" % dups[:5]))

    # 5. adjacent sums prime (sieve + trial division, must agree)
    sums = [seq[k] + seq[k + 1] for k in range(n - 1)]
    max_sum = max(sums) if sums else 0
    is_p = sieve(max_sum if max_sum >= 2 else 2)
    sieve_bad = []
    trial_bad = []
    disagree = []
    for k, s in enumerate(sums):
        a = (s >= 0 and is_p[s])
        b = is_prime_trial(s)
        if a != b:
            disagree.append((k + 1, s))
        if not a:
            sieve_bad.append((k + 1, seq[k], seq[k + 1], s))
        if not b:
            trial_bad.append((k + 1, seq[k], seq[k + 1], s))
    results.append(("adjacent-sums-prime/sieve", not sieve_bad,
                    "%d sums prime by sieve to %d" % (len(sums), max_sum) if not sieve_bad
                    else "composite sums (k,a_k,a_k+1,sum) e.g. %r" % sieve_bad[:5]))
    results.append(("adjacent-sums-prime/trial-division", not trial_bad and not disagree,
                    "%d sums prime by trial division; agrees with sieve" % len(sums)
                    if not trial_bad and not disagree
                    else "trial-division failures %r, disagreements %r" % (trial_bad[:5], disagree[:5])))

    # 6. coverage of 1..2000
    present = set(seq)
    missing = [m for m in range(1, COVER_UPTO + 1) if m not in present]
    results.append(("coverage-1..%d" % COVER_UPTO, not missing,
                    "every integer 1..%d occurs" % COVER_UPTO if not missing
                    else "%d missing, e.g. %r" % (len(missing), missing[:10])))

    # 7. parity alternation (consequence; consistency)
    par_bad = [k + 1 for k in range(n - 1) if (seq[k] - seq[k + 1]) % 2 == 0]
    results.append(("parity-alternates", not par_bad,
                    "consecutive entries have opposite parity" if not par_bad
                    else "same-parity neighbours at k=%r" % par_bad[:5]))

    # 8. informational
    M = 0
    while (M + 1) in present:
        M += 1
    results.append(("info", True, "a_1=%d, largest M with {1..M} contained = %d" % (seq[0], M)))
    return results


def all_pass(results):
    return all(ok for _, ok, _ in results)


def failed_names(results):
    return [name for name, ok, _ in results if not ok]


def negative_controls(text):
    """Corrupt copies of the data, re-serialize, and confirm the targeted check rejects each."""
    seq = json.loads(text)["sequence"]
    n = len(seq)
    present = set(seq)
    controls = []

    # (a) duplicate an entry: overwrite a middle entry with an earlier entry's value
    c = list(seq)
    c[n // 2] = c[0]
    controls.append(("duplicate-entry", json.dumps({"sequence": c}), "distinctness"))

    # (b) replace a middle entry with a fresh value of the same parity as its left
    #     neighbour, so that the left adjacent sum is even (>2) and hence composite
    c = list(seq)
    k = n // 3
    v = DECLARED_MAX * 3 + (c[k - 1] % 2)
    if v % 2 != c[k - 1] % 2:
        v += 1
    while v in present:
        v += 2
    c[k] = v
    controls.append(("composite-adjacent-sum", json.dumps({"sequence": c}), "adjacent-sums-prime/sieve"))

    # (c) remove the value 2000 (wherever it is), joining its neighbours only if it is
    #     at an end; if interior, replace it by a fresh value instead so the targeted
    #     failure is coverage
    c = list(seq)
    if COVER_UPTO in c:
        idx = c.index(COVER_UPTO)
        if idx == n - 1 or idx == 0:
            del c[idx]
        else:
            w = DECLARED_MAX * 5 + 1
            while w in present:
                w += 1
            c[idx] = w
    controls.append(("missing-2000", json.dumps({"sequence": c}), "coverage-1..%d" % COVER_UPTO))

    # (d) a zero entry
    c = list(seq)
    c[n - 1] = 0
    controls.append(("zero-entry", json.dumps({"sequence": c}), "positivity"))

    # (e) a float entry in the raw text
    c = list(seq)
    raw = json.dumps({"sequence": c})
    raw = raw.replace("[%d," % c[0], "[%d.0," % c[0], 1)
    controls.append(("float-entry", raw, "strict-parse"))

    out = []
    for name, corrupted, target in controls:
        res = run_checks(corrupted, check_declared=False)
        rejected = not all_pass(res) and target in failed_names(res)
        out.append((name, rejected, "rejected by %s" % ",".join(failed_names(res)) if rejected
                    else "NOT rejected by target %s (failed: %r)" % (target, failed_names(res))))
    return out


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py <data.json>")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        return 1
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    results = run_checks(text, check_declared=True)
    ok = all_pass(results)
    for name, passed, detail in results:
        print("%s %s: %s" % ("PASS" if passed else "FAIL", name, detail))

    neg_ok = True
    if ok:
        for name, rejected, detail in negative_controls(text):
            print("%s negative-control/%s: %s" % ("PASS" if rejected else "FAIL", name, detail))
            neg_ok = neg_ok and rejected
    ok = ok and neg_ok

    checked = ("finite sequence of %d pairwise distinct positive ints (max %d) with all %d adjacent sums "
               "prime (sieve + trial division) and containing every integer 1..%d; parity alternates; "
               "5 corrupted copies rejected. A finite prefix only: evidence for, not proof of, the infinite "
               "permutation." % (DECLARED_N, DECLARED_MAX, DECLARED_N - 1, COVER_UPTO))
    if ok:
        print("VERIFIED")
    else:
        checked = "FAILED: " + ", ".join(failed_names(results)) if not all_pass(results) else \
            "FAILED: a negative control was not rejected"
    print(json.dumps({"ok": ok, "checked": checked}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
