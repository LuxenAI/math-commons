#!/usr/bin/env python3
"""Independent checker for certificate "extremal" (sig-u-discrete-chebyshev-6-14).

Claim (made precise): over all real polynomials P with deg P <= 6 and
|P(k)| <= 1 for k = 0..14, the maximum of P(15) is 90421/7371 (a reduced fraction).

Proof structure:
  * upper bound: weights w_j on 7 distinct nodes x_j in {0..14} with
    sum_j w_j x_j^e = 15^e (e = 0..6), so P(15) = sum_j w_j P(x_j) <= sum_j |w_j|;
  * attainment: an explicit Q in S with Q(15) = sum_j |w_j|.

Exact arithmetic only (int, fractions.Fraction). Usage: python3 -I checker.py data.json
"""
import copy
import json
import re
import sys
from fractions import Fraction

CLAIMED = Fraction(90421, 7371)
DEG = 6
NPTS = 15          # constraint points 0..14
TARGET = 15        # evaluation point
_NUM_RE = re.compile(r"^(-?)([0-9]+)(?:/([0-9]+))?$")


class ParseError(Exception):
    pass


def parse_num(v):
    """Strict parse: Python int (not bool) or string 'p' / 'p/q'. No floats."""
    if isinstance(v, bool):
        raise ParseError("boolean is not a number: %r" % (v,))
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, str):
        m = _NUM_RE.match(v.strip())
        if not m:
            raise ParseError("not an exact rational string: %r" % (v,))
        sign, p, q = m.group(1), int(m.group(2)), m.group(3)
        q = 1 if q is None else int(q)
        if q == 0:
            raise ParseError("zero denominator: %r" % (v,))
        f = Fraction(p, q)
        return -f if sign else f
    raise ParseError("unsupported number type %s: %r" % (type(v).__name__, v))


def is_reduced_string(v):
    if isinstance(v, int) and not isinstance(v, bool):
        return True
    if not isinstance(v, str):
        return False
    m = _NUM_RE.match(v.strip())
    if not m:
        return False
    p = int(m.group(2))
    q = 1 if m.group(3) is None else int(m.group(3))
    if q <= 0:
        return False
    a, b = p, q
    while b:
        a, b = b, a % b
    return a == 1 or (p == 0 and q == 1)


def horner(coeffs_asc, x):
    acc = Fraction(0)
    for c in reversed(coeffs_asc):
        acc = acc * x + c
    return acc


def lagrange_at(nodes, j, t):
    num = Fraction(1)
    for i, xi in enumerate(nodes):
        if i != j:
            num *= Fraction(t - xi, nodes[j] - xi)
    return num


def sign(f):
    return (f > 0) - (f < 0)


def verify(data):
    """Return list of (ok, message). Never raises on malformed data."""
    res = []

    def chk(ok, msg):
        res.append((bool(ok), msg))
        return bool(ok)

    if not isinstance(data, dict):
        chk(False, "top-level JSON is an object")
        return res

    # --- 1/2. answer -----------------------------------------------------
    try:
        ans_raw = data["answer"]
        ans = parse_num(ans_raw)
        chk(True, "answer parses exactly: %s" % ans)
    except (KeyError, ParseError) as e:
        chk(False, "answer parses exactly (%s)" % e)
        return res
    chk(ans == CLAIMED, "answer equals claimed value 90421/7371 (got %s)" % ans)
    chk(is_reduced_string(ans_raw), "answer string %r is a reduced fraction p/q with q>0" % (ans_raw,))

    # --- 3. nodes --------------------------------------------------------
    nodes = data.get("nodes")
    ok_nodes = (isinstance(nodes, list) and len(nodes) == DEG + 1
                and all(isinstance(x, int) and not isinstance(x, bool) for x in nodes))
    chk(ok_nodes, "nodes: list of %d Python integers" % (DEG + 1))
    if not ok_nodes:
        return res
    chk(all(0 <= x <= NPTS - 1 for x in nodes), "nodes all lie in {0,...,%d}: %s" % (NPTS - 1, nodes))
    chk(len(set(nodes)) == len(nodes), "nodes pairwise distinct")
    in_range = all(0 <= x <= NPTS - 1 for x in nodes) and len(set(nodes)) == len(nodes)

    # --- 4. weights ------------------------------------------------------
    try:
        wr = data["dual_weights"]
        if not isinstance(wr, list):
            raise ParseError("dual_weights is not a list")
        w = [parse_num(v) for v in wr]
        chk(len(w) == len(nodes), "dual_weights: %d exact rationals, one per node" % len(w))
    except (KeyError, ParseError) as e:
        chk(False, "dual_weights parse exactly (%s)" % e)
        return res
    if len(w) != len(nodes):
        return res

    # --- 5. moment identities sum w_j x_j^e = 15^e ------------------------
    for e in range(DEG + 1):
        lhs = sum((wj * Fraction(xj) ** e for wj, xj in zip(w, nodes)), Fraction(0))
        rhs = Fraction(TARGET) ** e
        chk(lhs == rhs, "moment e=%d: sum_j w_j x_j^%d = %s, 15^%d = %s" % (e, e, lhs, e, rhs))

    # --- 6. cross-check weights are Lagrange values l_j(15) ---------------
    if len(set(nodes)) == len(nodes):
        lag = [lagrange_at(nodes, j, TARGET) for j in range(len(nodes))]
        chk(lag == w, "cross-check: w_j equals Lagrange basis l_j(15) recomputed from nodes")
    else:
        chk(False, "cross-check: Lagrange basis needs distinct nodes")

    # --- 7. upper bound value -------------------------------------------
    l1 = sum((abs(x) for x in w), Fraction(0))
    chk(l1 == ans, "upper bound: sum_j |w_j| = %s equals answer" % l1)
    chk(in_range, "upper bound argument valid: |P(x_j)|<=1 is a constraint at every node")

    # --- 8. Q coefficients ----------------------------------------------
    try:
        cr = data["P_coefficients_ascending"]
        if not isinstance(cr, list):
            raise ParseError("P_coefficients_ascending is not a list")
        coeffs = [parse_num(v) for v in cr]
        chk(len(coeffs) == DEG + 1, "Q: %d rational coefficients a_0..a_6, so deg Q <= 6" % len(coeffs))
    except (KeyError, ParseError) as e:
        chk(False, "Q coefficients parse exactly (%s)" % e)
        return res
    if len(coeffs) != DEG + 1:
        return res
    qv = [horner(coeffs, k) for k in range(NPTS + 1)]

    # --- 9. listed values agree with coefficients ------------------------
    try:
        vr = data["P_values_at_0_to_15"]
        if not isinstance(vr, list):
            raise ParseError("P_values_at_0_to_15 is not a list")
        listed = [parse_num(v) for v in vr]
        ok_len = len(listed) == NPTS + 1
        chk(ok_len, "Q values: %d listed values for k=0..15" % len(listed))
        if ok_len:
            bad = [k for k in range(NPTS + 1) if listed[k] != qv[k]]
            chk(not bad, "Q values: listed Q(k) match Horner evaluation for k=0..15%s"
                % ("" if not bad else " (mismatch at k=%s)" % bad))
    except (KeyError, ParseError) as e:
        chk(False, "Q values parse exactly (%s)" % e)

    # --- 10. feasibility |Q(k)|<=1 for k=0..14 -----------------------------
    for k in range(NPTS):
        chk(abs(qv[k]) <= 1, "feasibility: |Q(%d)| = %s <= 1" % (k, abs(qv[k])))

    # --- 11. attainment ------------------------------------------------
    chk(qv[TARGET] == ans, "attainment: Q(15) = %s equals answer" % qv[TARGET])

    # --- 12. complementary slackness consistency ------------------------
    chk(all(x != 0 for x in w), "all dual weights nonzero")
    cs_bad = [xj for wj, xj in zip(w, nodes)
              if not (0 <= xj <= NPTS - 1) or qv[xj] != sign(wj)]
    chk(not cs_bad, "equality conditions: Q(x_j) = sign(w_j) at every node%s"
        % ("" if not cs_bad else " (fails at %s)" % cs_bad))
    return res


def negative_controls(data):
    """Corrupted copies; each must be rejected by verify()."""
    out = []

    def add(name, mutate):
        d = copy.deepcopy(data)
        try:
            mutate(d)
            r = verify(d)
            rejected = not all(ok for ok, _ in r)
        except Exception as e:  # any crash also counts as rejection, but note it
            rejected = True
            name += " [raised %s]" % type(e).__name__
        out.append((rejected, name))

    def fr(f):
        return "%d/%d" % (f.numerator, f.denominator)

    def bump_answer(d):
        d["answer"] = fr(parse_num(d["answer"]) + Fraction(1, 10 ** 6))

    def bump_weight(d):
        d["dual_weights"][3] = fr(parse_num(d["dual_weights"][3]) + Fraction(1, 1000))

    def bump_coeff(d):
        d["P_coefficients_ascending"][6] = fr(parse_num(d["P_coefficients_ascending"][6]) + Fraction(1, 10 ** 9))

    def scale_q(d):
        s = Fraction(1001, 1000)
        c = [parse_num(v) * s for v in d["P_coefficients_ascending"]]
        d["P_coefficients_ascending"] = [fr(x) for x in c]
        d["P_values_at_0_to_15"] = [fr(horner(c, k)) for k in range(NPTS + 1)]
        d["answer"] = fr(horner(c, TARGET))

    def node_out(d):
        d["nodes"][-1] = 15

    def node_dup(d):
        d["nodes"][1] = d["nodes"][0]

    def smuggle_float(d):
        d["dual_weights"][0] = "0.2417582417582418"  # decimal string, not exact p/q

    def unreduced(d):
        a = parse_num(d["answer"])
        d["answer"] = "%d/%d" % (2 * a.numerator, 2 * a.denominator)

    add("answer + 1/10^6", bump_answer)
    add("dual weight w_3 + 1/1000", bump_weight)
    add("coefficient a_6 + 1/10^9 (values left unchanged)", bump_coeff)
    add("Q scaled by 1001/1000 with consistent values and answer", scale_q)
    add("last node replaced by 15 (outside constraint set)", node_out)
    add("duplicated node", node_dup)
    add("decimal (inexact) string smuggled into dual_weights", smuggle_float)
    add("answer written unreduced as 2p/2q", unreduced)
    return out


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        return 1

    def no_float(s):
        raise ParseError("float literal in JSON: %s" % s)

    def no_const(s):
        raise ParseError("non-finite constant in JSON: %s" % s)

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as fh:
            data = json.load(fh, parse_float=no_float, parse_constant=no_const)
    except (OSError, ValueError, ParseError) as e:
        print("FAIL load data: %s" % e)
        print(json.dumps({"ok": False, "checked": "could not load data exactly"}))
        return 1

    results = verify(data)
    all_ok = True
    for ok, msg in results:
        print("%s %s" % ("PASS" if ok else "FAIL", msg))
        all_ok = all_ok and ok

    for rejected, name in negative_controls(data):
        print("%s negative control rejected: %s" % ("PASS" if rejected else "FAIL", name))
        all_ok = all_ok and rejected

    checked = ("max{P(15): deg P<=6, |P(k)|<=1 for k=0..14} = 90421/7371 (reduced): "
               "dual weights on 7 distinct nodes in {0..14} satisfy sum w_j x_j^e = 15^e "
               "for e=0..6 (and equal Lagrange l_j(15)), sum|w_j| = 90421/7371 gives the "
               "upper bound; explicit degree-6 Q with |Q(k)|<=1 for k=0..14 and "
               "Q(15) = 90421/7371 attains it; listed values match coefficients; "
               "%d negative controls rejected" % len(negative_controls(data)))
    if all_ok:
        print("VERIFIED")
        print(json.dumps({"ok": True, "checked": checked}))
        return 0
    print("NOT VERIFIED")
    print(json.dumps({"ok": False, "checked": "one or more checks failed; see FAIL lines"}))
    return 1


if __name__ == "__main__":
    sys.exit(main())
