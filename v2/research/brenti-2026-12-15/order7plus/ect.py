r"""Hypothesis (A) of Theorem G:  ECT(mu, b)  <=>  W_k := W(M_b, ..., M_{b+k-1}) > 0 on (0, b), k = 1..mu
(GLUING.md Definition 1.4; needs b >= mu+1 so that W_k is continuous on R).

Two exact methods, run on every unit piece [j, j+1], j = 0..b-1 (local t = x - j):
  * Bernstein: scaled integer Bernstein coefficients of the piece polynomial, dyadic subdivision of [0,1].
    A leaf [l, r) is accepted iff all coefficients are >= 0, at least one is > 0 (=> W > 0 on (l, r)),
    and, when its left end l is a point of (0, b) (any l except x = 0), the first coefficient, which is
    W(l) (right-hand piece; W is continuous), is > 0.  The leaves of a piece partition [0,1), so the
    accepted leaves of all pieces cover (0, b) exactly.
  * Sturm: number of distinct roots of the piece polynomial in the open (0,1) (endpoint roots divided
    out), plus the sign at t = 1/2, plus exact values at the interior knots from BOTH adjacent pieces.
The item passes iff both methods pass.  A failure is reported with an exact rational point and value.
"""
from fractions import Fraction
from math import factorial
import flint
from core import wronsk_piece, scaled_leaf_poly, bern_int, poly_eval, sturm_distinct_roots_open01, wronsk_exact

MAXLEVEL = 14


def bern_tree(p, n, internal_left0, maxlevel=MAXLEVEL):
    """Certify p > 0 on [0,1) (with p(0) > 0 required iff internal_left0) or on (0,1) otherwise.
    Returns (ok, code, stats, witness).  code is a preorder string: '1' = split in halves, '0' = leaf."""
    code = []
    stats = {'leaves': 0, 'maxlevel': 0}
    witness = []

    def rec(num, L):
        Q = scaled_leaf_poly(p, n, num, L)
        beta = bern_int(Q, n)
        need0 = (num > 0) or internal_left0
        ok = all(c >= 0 for c in beta) and any(c > 0 for c in beta) and (not need0 or beta[0] > 0)
        if ok:
            code.append('0')
            stats['leaves'] += 1
            stats['maxlevel'] = max(stats['maxlevel'], L)
            return True
        # genuine negative / zero at a leaf endpoint inside the domain?
        if need0 and beta[0] <= 0:
            witness.append((Fraction(num, 2 ** L), beta[0]))
            return False
        if L >= maxlevel:
            witness.append(('maxlevel', Fraction(num, 2 ** L)))
            return False
        code.append('1')
        return rec(2 * num, L + 1) and rec(2 * num + 1, L + 1)
    ok = rec(0, 0)
    return ok, ''.join(code), stats, witness


def ect_item(mu, b, maxlevel=MAXLEVEL):
    """Certify ECT(mu,b).  Returns a JSON-able dict (deterministic)."""
    assert b >= mu + 1
    out = {'item': 'ECT', 'mu': mu, 'b': b, 'wronskians': [], 'pass': True}
    for k in range(1, mu + 1):
        wk = {'k': k, 'pieces': [], 'pass': True}
        for j in range(b):
            p = wronsk_piece(b, k, j)
            n = p.degree()
            rec = {'j': j, 'degree': n}
            if p.is_zero():
                rec.update(bernstein_ok=False, sturm_ok=False, note='zero polynomial')
                wk['pass'] = False
                wk['pieces'].append(rec)
                continue
            okB, code, st, wit = bern_tree(p, n, internal_left0=(j >= 1), maxlevel=maxlevel)
            rec['bernstein_ok'] = okB
            rec['bernstein_code'] = code
            rec['bernstein_leaves'] = st['leaves']
            rec['bernstein_maxlevel'] = st['maxlevel']
            nroots = sturm_distinct_roots_open01(p)
            mid = poly_eval(p, Fraction(1, 2))
            rec['sturm_roots_open'] = nroots
            rec['mid_sign'] = (mid > 0) - (mid < 0)
            sturm_ok = (nroots == 0 and mid > 0)
            # knot value at x = j (j >= 1) from both sides
            if j >= 1:
                left = poly_eval(wronsk_piece(b, k, j - 1), Fraction(1))
                right = poly_eval(p, Fraction(0))
                rec['knot_continuous'] = (left == right)
                rec['knot_sign'] = (right > 0) - (right < 0)
                sturm_ok = sturm_ok and left == right and right > 0
            rec['sturm_ok'] = sturm_ok
            if not (okB and sturm_ok):
                wk['pass'] = False
                # exact negative witness: scan rationals on the piece for a value <= 0
                best = None
                for den in (64, 1024):
                    for num in range(1 if j == 0 else 0, den):
                        v = poly_eval(p, Fraction(num, den))
                        if best is None or v < best[0]:
                            best = (v, Fraction(num, den))
                    if best[0] <= 0:
                        break
                x = j + best[1]
                scale = 1
                for i in range(k):
                    scale *= factorial(b + i - 1)
                val = wronsk_exact(b, k, x)
                assert val * scale == best[0]          # independent evaluator agrees
                rec['min_scan_x'] = str(x)
                rec['min_scan_value'] = str(val)
                rec['min_scan_sign'] = (val > 0) - (val < 0)
                if wit:
                    rec['bernstein_witness'] = [str(w[0]) if not isinstance(w[0], str) else w[0] for w in wit[:1]]
            wk['pieces'].append(rec)
        if not wk['pass']:
            out['pass'] = False
        wk['leaves'] = sum(r.get('bernstein_leaves', 0) for r in wk['pieces'])
        out['wronskians'].append(wk)
    out['leaves'] = sum(w['leaves'] for w in out['wronskians'])
    return out


if __name__ == '__main__':
    import sys, json
    mu, b = int(sys.argv[1]), int(sys.argv[2])
    r = ect_item(mu, b)
    print(json.dumps({'mu': mu, 'b': b, 'pass': r['pass'], 'leaves': r['leaves'],
                      'fails': [(w['k'], p['j']) for w in r['wronskians'] for p in w['pieces']
                                if not (p.get('bernstein_ok') and p.get('sturm_ok'))]}))
