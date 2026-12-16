"""Assemble exact negative witnesses for K_{m,a}, m=2..7, a=1..m+3, verify each with the
independent truncated-power evaluator (tpcheck.K_tp), and write the certificate.
Sources: (W) fully-confluent negatives from wfast (equally spaced points around x0),
         (F) float-search negatives confirmed exactly (confirm_*.jsonl),
         (P) block-factorisation propagation K_{m,a}(s0,s') = M_a(s0) K_{m-1,a+1}(s') for s' >= a.
"""
import json, sys, os
from fractions import Fraction as F
from bsk import K_exact
from tpcheck import K_tp

HERE = os.path.dirname(os.path.abspath(__file__))

def spaced(m, a, x0, maxden=10**12):
    """points x0 + h*(t - c) with h = 1/den, c chosen to keep the points in the cell of x0 when possible"""
    for den in list(range(2, 60)) + [64, 100, 128, 200, 256, 500, 1000, 2000, 4096, 10**4, 10**5, 10**6, 10**7, 10**8, 10**9, 10**10]:
        h = F(1, den)
        for c in [F(0), F(m - 1, 2), F(m - 1)]:
            s = [x0 + h * (t - c) for t in range(m)]
            if s[0] < 0:
                continue
            if K_exact(m, a, s) < 0:
                return s
    return None

def has_int_where_M1(m, a, s):
    return a == 1 and any(x.denominator == 1 for x in s)

wit = {}
src = {}
# (W): fully confluent negatives (exact rational x0 from wfast_all.jsonl)
for line in open(os.path.join(HERE, 'wfast_all.jsonl')):
    if not line.startswith('{'):
        continue
    d = json.loads(line)
    m, a = d['m'], d['a']
    if not (2 <= m <= 7 and 1 <= a <= m + 3):
        continue
    for neg in d['NEG']:
        if (m, a) in wit:
            break
        x0 = F(neg['x'])
        s = spaced(m, a, x0)
        if s is not None and not has_int_where_M1(m, a, s):
            wit[(m, a)] = s
            src[(m, a)] = 'W: all m points clustered at x0=%s (fully confluent kernel negative there)' % neg['x']
# (F): float-search negatives, confirmed exactly
for fn in ['confirm_m2to6.jsonl', 'confirm_m7.jsonl']:
    p = os.path.join(HERE, fn)
    if not os.path.exists(p):
        continue
    for line in open(p):
        if not line.startswith('{'):
            continue
        d = json.loads(line)
        m, a = d['m'], d['a']
        if (m, a) in wit or not d.get('exact_witness_s'):
            continue
        s = [F(x) for x in d['exact_witness_s']]
        if has_int_where_M1(m, a, s):
            # nudge integer coordinates by a tiny amount upward if that keeps the sign
            s2 = [x + F(1, 10**6) if x.denominator == 1 else x for x in s]
            if sorted(s2) == s2 and len(set(s2)) == m and K_exact(m, a, s2) < 0:
                s = s2
            else:
                continue
        wit[(m, a)] = s
        src[(m, a)] = 'F: float search (pattern %s) + exact rational rounding' % d.get('pattern')
# (P): propagation from top-cell negatives
w54 = [F(19, 5), F(96, 25), F(97, 25), F(98, 25), F(99, 25)]
w65 = [F(14, 3), F(85, 18), F(43, 9), F(29, 6), F(44, 9), F(89, 18)]
prop = {(6, 3): [F(3, 2)] + w54, (7, 2): [F(1), F(5, 2)] + w54, (7, 4): [F(2)] + w65,
        (5, 4): w54, (6, 5): w65}
for k, s in prop.items():
    if k not in wit:
        wit[k] = s
        src[k] = 'P: block factorisation K_{m,a}(s0,s\') = M_a(s0) K_{m-1,a+1}(s\') with all s\' >= a; top-cell negative of a smaller kernel'

out = []
for (m, a) in sorted(wit):
    s = wit[(m, a)]
    assert all(s[i] < s[i + 1] for i in range(m - 1)) and s[0] >= 0
    k1 = K_exact(m, a, s)
    k2 = K_tp(m, a, s)
    assert k1 == k2 and k1 < 0, (m, a)
    out.append({'m': m, 'a': a, 's': [str(x) for x in s], 'K': str(k1), 'K_float': float(k1),
                'source': src[(m, a)]})
    print(m, a, float(k1), src[(m, a)][:40], flush=True)
json.dump(out, open(os.path.join(HERE, 'witnesses.json'), 'w'), indent=1)
missing = [(m, a) for m in range(2, 8) for a in range(1, m + 4) if (m, a) not in wit]
print('no witness for:', missing)
