r"""Completeness, canonical-form and spot re-derivation audit of the certificates of this directory
(written when the certifier was resumed after the container restart; not a proof step by itself, it checks
that the stored certificates are complete and say what README.md says they say).

For each chain (r, theta) given on the command line:
  F  every certs/*_r{r}*.json file is in canonical form (json.dumps(sort_keys=True, separators=(',', ':')) plus a
     newline reproduces the file byte for byte) and has no timing field (no key with a word time, times, timing, wall,
     elapsed, date, seconds, sec or s);
  T  certs/threshold_r{r}.json: candidate == theta, the rejected thetas are exactly r+1..theta-1, each with an
     exact value W_k(x) <= 0 of a Wronskian of ECT(mu, theta' + r - mu), and the candidate's sampled stages are
     mu = r..2.  Third route: every rejection value is recomputed with ../order7plus/check_chain.py's own
     primitives (Cox-de Boor pieces over Q[t], Bareiss over Q[t]) at the recorded x and must be equal;
  A  certs/ect_r{r}_t{theta}.json: item list ECT(mu, theta+r-mu), mu = 2..r; every item has the Wronskians
     k = 1..mu, each with the pieces j = 0..b-1, every piece accepted (piece_ok, bernstein_ok, leaves ==
     number of '0' in its code, interior knots equal and > 0), item leaf counts consistent, pass flags True;
  C  certs/cae_r{r}_t{theta}.json: item list (mu, theta+r-mu, n0), mu = 3..r, n0 = 2..mu-1 (GLUING-AE
     Corollary 5.1); per item: cells == the cell-count formula == primary_positive (no fallback needed),
     no zero, no negative, nothing unresolved, a 64-hex primary digest, and the secondary counts when present;
     total_cells consistent; pass flags True;
  S  certs/s1s2_r{r}_t{theta}.json: S2 values stored for every 1 <= m <= r, 0 <= k <= n <= theta-2 (count
     r*theta*(theta-1)/2), all > 0.  Third route for S2: every stored value is recomputed from the explicit
     formula A(n,k) = sum_{j<=k} (-1)^j C(n+1,j) (k+1-j)^n (E(n,k) = A(n+1,k)) and a Fraction Gaussian
     elimination, and must be equal; S1 values stored for m <= r and sigma = 1/2..theta-1/2, all > 0.
Also: certs/controls.json says all_behave; and (X5) bsp.bareiss_leading_minors equals bsp.laplace_det for
every k and every piece of ECT(7,11) and ECT(8,13) (the cross-check of the certifier's Bareiss stated in
README.md section 2.2).

Usage: python3 -I -B audit_certs.py 7:11 8:13 ...
"""
import sys, os, json, re
from fractions import Fraction
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'order7plus'))
import check_chain                                                    # noqa: E402  (primitives only)
import bsp                                                            # noqa: E402

TIMING = re.compile(r'(^|_)(time|times|timing|wall|elapsed|date|seconds|sec|s)(_|$)', re.I)


def canonical(fn):
    raw = open(fn, 'rb').read()
    obj = json.loads(raw)
    ok = (json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n').encode() == raw
    bad_keys = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if TIMING.search(k):
                    bad_keys.append(k)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    return obj, ok and not bad_keys, bad_keys


def W_checkchain(b, k, x):
    """W_k(x) for M_b..M_{b+k-1} with check_chain's own pieces and Bareiss over Q[t]."""
    j = x.numerator // x.denominator
    A = [[check_chain.pdiff(check_chain.piece(b + i, j), r) for i in range(k)] for r in range(k)]
    return check_chain.peval(check_chain.bareiss_det(A), x - j)


def euler_explicit(n, k):
    """E(n,k) = A(n+1,k) by the explicit alternating sum (independent of the recurrence of s1s2.py)."""
    if k < 0 or k > n:
        return 0
    N = n + 1
    return sum((-1) ** j * comb(N + 1, j) * (k + 1 - j) ** N for j in range(k + 1))


def audit(r, th):
    msgs, ok = [], True

    def need(cond, what):
        nonlocal ok
        if not cond:
            ok = False
            msgs.append('FAIL ' + what)

    files = {'threshold': f'certs/threshold_r{r}.json', 'ect': f'certs/ect_r{r}_t{th}.json',
             'cae': f'certs/cae_r{r}_t{th}.json', 's1s2': f'certs/s1s2_r{r}_t{th}.json'}
    C = {}
    for k, p in files.items():
        obj, canon, bad = canonical(os.path.join(HERE, p))
        need(canon, f'{p} not canonical or has timing keys {bad[:3]}')
        C[k] = obj
    # ---- T
    t = C['threshold']
    need(t['r'] == r and t['candidate'] == th, 'threshold candidate')
    need([x['theta'] for x in t['rejected']] == list(range(r + 1, th)), 'rejected thetas are not r+1..theta-1')
    need([s[0] for s in t['candidate_stages_sampled']] == list(range(r, 1, -1)), 'candidate stages')
    top_only, xs = True, []
    for x in t['rejected']:
        mu, b, k = x['mu'], x['b'], x['k']
        need(b == x['theta'] + r - mu and b >= mu + 1 and 1 <= k <= mu, f'rejection record {x["theta"]}')
        X, V = Fraction(x['x']), Fraction(x['W_k(x)'])
        need(0 < X < b and V <= 0 and x['sign'] == (V > 0) - (V < 0), f'rejection value {x["theta"]}')
        need(W_checkchain(b, k, X) == V, f'third route disagrees at theta={x["theta"]}')
        top_only &= (mu == r)
        xs.append(X)
    # ---- A
    e = C['ect']
    want = [(mu, th + r - mu) for mu in range(2, r + 1)]
    need([(it['mu'], it['b']) for it in e['items']] == want and e['pass'] is True, 'ECT item list / pass')
    nW = nleaves = 0
    for it in e['items']:
        mu, b = it['mu'], it['b']
        need(it['pass'] is True and [w['k'] for w in it['wronskians']] == list(range(1, mu + 1)), f'ECT({mu},{b}) ks')
        il = 0
        for w in it['wronskians']:
            nW += 1
            need(w['pass'] is True and [p['j'] for p in w['pieces']] == list(range(b)), f'ECT({mu},{b}) W_{w["k"]} pieces')
            wl = 0
            for p in w['pieces']:
                code = p.get('bernstein_code', '')
                need(p['piece_ok'] is True and p['bernstein_ok'] is True and p['degree'] >= 0
                     and p['bernstein_leaves'] == code.count('0') >= 1
                     and code.count('0') == code.count('1') + 1, f'ECT({mu},{b}) W_{w["k"]} piece {p["j"]}')
                if p['j'] >= 1:
                    need(p['knot_equal'] is True and p['knot_sign'] == 1, f'ECT({mu},{b}) knot {p["j"]}')
                wl += p['bernstein_leaves']
            need(w['leaves'] == wl, 'W leaves')
            il += wl
        need(it['leaves'] == il, 'item leaves')
        nleaves += il
    # ---- C
    g = C['cae']
    items = [(mu, th + r - mu, n0) for mu in range(3, r + 1) for n0 in range(2, mu)]
    need(g['item_list'] == [list(x) for x in items] and [(i['mu'], i['b'], i['n0']) for i in g['items']] == items
         and g['pass'] is True, 'C_ae item list / pass')
    tot = 0
    sec_all = all('digest_secondary' in i for i in g['items'])
    sec_none = all('digest_secondary' not in i for i in g['items'])
    need(sec_all or sec_none, 'secondary points present for some items only')
    for i in g['items']:
        mu, n0 = i['mu'], i['n0']
        N = mu - n0
        f = comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)
        need(i['N'] == N and i['cells'] == i['cells_formula'] == f == i['primary_positive']
             and i['primary_zero'] == 0 and i['primary_negative'] == 0 and i['negative_count'] == 0
             and not i['fallback_exceptions'] and not i['unresolved_cells'] and not i['negative_values']
             and re.fullmatch(r'[0-9a-f]{64}', i['digest_primary']) and i['pass'] is True, f'C_ae item {i["name"]}')
        if sec_all:
            need(i['secondary'] == {'pos': f, 'zero': 0, 'neg': 0}
                 and re.fullmatch(r'[0-9a-f]{64}', i['digest_secondary']), f'C_ae secondary {i["name"]}')
        tot += i['cells']
    need(g['total_cells'] == tot, 'total cells')
    # ---- S
    s = C['s1s2']
    need(s['r'] == r and s['theta'] == th and s['S2_required_nmax'] == th - 2 and s['pass'] is True
         and s['pass_S2'] is True, 's1s2 header')
    cnt = 0
    for m in range(1, r + 1):
        rows = s['S2_values_required'][str(m)]
        need([x['n'] for x in rows] == list(range(th - 1)), f'S2 rows m={m}')
        for x in rows:
            n = x['n']
            need(len(x['D']) == n + 1, f'S2 row length m={m} n={n}')
            for k, v in enumerate(x['D']):
                v = int(v)
                need(v > 0, f'S2 value m={m} n={n} k={k}')
                A = [[euler_explicit(n + a, k + c) for c in range(m)] for a in range(m)]
                need(bsp.frac_gauss_det(A) == v, f'S2 third route m={m} n={n} k={k}')
                cnt += 1
    need(cnt == s['S2_count_required'] == r * th * (th - 1) // 2, 'S2 count')
    n1 = 0
    for m in range(1, r + 1):
        vals = s['S1_values'][str(m)]
        need([Fraction(v['sigma']) for v in vals] == [Fraction(2 * i + 1, 2) for i in range(th)], f'S1 sigmas m={m}')
        need(all(Fraction(v['K']) > 0 for v in vals), f'S1 values m={m}')
        n1 += len(vals)
    need(n1 == s['S1_count'] == r * th and s['S1_all_positive'] is True
         and s['S1_last_equals_triangular_product'] is True and s['window_guard_ok'] is True, 'S1 count/flags')
    info = (f'threshold: {len(t["rejected"])} rejections recomputed by check_chain primitives, all at the top stage '
            f'{top_only}, x in [{min(xs) if xs else "-"}, {max(xs) if xs else "-"}]; ECT: {len(e["items"])} items, '
            f'{nW} W, {nleaves} leaves; C_ae: {len(g["items"])} items, {tot} cells, secondary '
            f'{"yes" if sec_all else "no"}; S2: {cnt} values = explicit-formula route; S1: {n1} values')
    return ok, info, msgs


def x5():
    good = True
    for mu, b in [(7, 11), (8, 13)]:
        for j in range(b):
            A = [[bsp.dpiece(b + i, j, r) for i in range(mu)] for r in range(mu)]
            bm = bsp.bareiss_leading_minors(A)
            good &= bm is not None and all(bm[k - 1] == bsp.laplace_det(lambda r, i: A[r][i], k)
                                           for k in range(1, mu + 1))
    return good


def main(args):
    allok = True
    for a in args:
        r, th = map(int, a.split(':'))
        ok, info, msgs = audit(r, th)
        allok &= ok
        print(f'AUDIT (r={r}, theta={th}): {"COMPLETE" if ok else "*** INCOMPLETE ***"}; {info}', flush=True)
        for m in msgs[:20]:
            print('   ' + m, flush=True)
    ctl, canon, _ = canonical(os.path.join(HERE, 'certs', 'controls.json'))
    c_ok = ctl['all_behave'] is True and all(c['rejected'] for c in ctl['controls']) and canon
    print(f'AUDIT controls.json: {"all controls rejected as required" if c_ok else "*** NOT OK ***"} '
          f'({len(ctl["controls"])} controls)', flush=True)
    g = x5()
    print(f'X5 Bareiss leading minors == Laplace expansion on every piece of ECT(7,11), ECT(8,13): {g}', flush=True)
    allok &= c_ok and g
    print(f'AUDIT: {"ALL CERTIFICATES COMPLETE AND CONSISTENT" if allok else "*** PROBLEMS FOUND ***"}', flush=True)
    return allok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:]) else 1)
