r"""The (C_ae) gate of GLUING-AE (Lemma 3.3, Lemma 3.4, Corollary 5.1) for the a.e. chain (r, theta).

Items: for every stage mu = 3..r with b = theta + r - mu and every 2 <= n0 <= mu-1 (N = mu - n0):
    H(x) := H^{(mu,b)}_{n0-1}(x) = det[U_1(b), U_1'(b), ..., U_1^{(n0-2)}(b), U_1(x_1), ..., U_1(x_N)],
    U_1 = (M_{b+1}, ..., M_{b+mu-1})                          ((mu-1) x (mu-1); GLUING section 1.5)
Cells (GLUING-AE Lemma 3.3):  c in Z^N with b <= c_1 <= ... <= c_N and c_r <= b + n0 + r - 2 (r = 1..N);
    C_c = {x : c_r < x_r < c_r + 1, x_r < x_{r+1} whenever c_r = c_{r+1}}.
(C_ae) for the item holds iff every cell contains a point p with H(p) != 0 (GLUING-AE Lemma 3.4, given
G_ae of the stage below; then H(p) > 0 automatically, and a negative value contradicts Lemma 3.2).

Points (deterministic).  A group is a maximal run of equal c_r, of size g and integer part c; inside a group
the k-th coordinate (k = 0..g-1) is c + t_k with
    primary   t_k = (k+1) * floor(64/(g+1)) / 64,
    secondary t_k = ((k+1) * floor(1000/(g+1)) + 3) / 1024     (a second, sanity-only point; required >= 0),
    fallback  (only if the primary value is exactly 0): g distinct numerators drawn from 1..4095 over 4096 by
              random.Random(f'{mu},{b},{n0},{cell},{attempt}'), sorted; recorded explicitly in the certificate.
All three put x in C_c: 0 < t_0 < ... < t_{g-1} < 1 inside every group (g <= 12 here).

Evaluation (exact).  Row i (order q = b+1+i) is scaled by s_i = (q-1)! * W^{q-1} > 0, W the common
denominator of the point (64, 1024 or 4096).  Then every entry is an integer:
    derivative column k: piece(q,b)^{(k)}(0) * W^{q-1}      (two-sided: equal to piece(q,b-1)^{(k)}(1) * W^{q-1},
                                                             checked for every row and k)
    point column x_r = c_r + u_r/W: W^{q-1} * piece(q, c_r)(u_r/W)    (H = H_c on the closure of C_c, Lemma 3.3(c))
and det is taken by flint fmpz_mat.det.  H(p) = det / prod_i s_i, recorded in the digest as a reduced
fraction.  sign H(p) = sign det.

Digest: sha256 over the lines  "c_1,..,c_N|u_1,..,u_N|W|num/den"  in lexicographic cell order (num/den = H(p)
reduced); cae_replay.py recomputes the same lines independently (Cox-de Boor values, derivative formula,
integer Bareiss, a different cell enumeration) and must produce the same digest.

Usage: python3 -I -B cae.py r theta [--out FILE] [--no-secondary]
"""
import sys, os, json, time, hashlib, random
from fractions import Fraction
from math import comb, factorial, gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
from bsp import piece, dpiece, peval, peval_scaled

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_FALLBACK = 20


def chain_items(r, theta):
    """Exactly the (C_ae,mu) items of GLUING-AE Corollary 5.1 for (m, a) = (r, theta)."""
    return [(mu, theta + r - mu, n0) for mu in range(3, r + 1) for n0 in range(2, mu)]


def cells(mu, b, n0):
    """Generator of the cells c of D^{(mu,b)}_{n0} in lexicographic order (recursive enumeration from the
    definition: b <= c_1 <= ... <= c_N, c_r <= b + n0 + r - 2)."""
    N = mu - n0

    def rec(pre):
        if len(pre) == N:
            yield tuple(pre)
            return
        rr = len(pre) + 1                                         # 1-based index of the next coordinate
        lo = pre[-1] if pre else b
        for c in range(lo, b + n0 + rr - 2 + 1):
            yield from rec(pre + [c])
    yield from rec([])


def cell_count_formula(N, n0):
    return comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)


def group_sizes(c):
    g = []
    for i, ci in enumerate(c):
        if i and ci == c[i - 1]:
            g[-1] += 1
        else:
            g.append(1)
    return g


def primary_point(c):
    us = []
    for g in group_sizes(c):
        s = 64 // (g + 1)
        us += [(k + 1) * s for k in range(g)]
    return us, 64


def secondary_point(c):
    us = []
    for g in group_sizes(c):
        s = 1000 // (g + 1)
        us += [(k + 1) * s + 3 for k in range(g)]
    return us, 1024


def fallback_point(mu, b, n0, c, attempt):
    rng = random.Random(f'{mu},{b},{n0},{",".join(map(str, c))},{attempt}')
    us = []
    for g in group_sizes(c):
        us += sorted(rng.sample(range(1, 4096), g))
    return us, 4096


def in_cell(c, us, W):
    """x = c + u/W lies in C_c."""
    if not all(0 < u < W for u in us):
        return False
    for i in range(1, len(c)):
        if c[i] == c[i - 1] and not us[i] > us[i - 1]:
            return False
    return True


class Item:
    """One (C_ae) item.  mode: 'normal'; synthetic controls 'dupcol' (a derivative column duplicated:
    H == 0) and 'negcol' (one derivative column negated: H <= 0)."""

    def __init__(self, mu, b, n0, mode='normal'):
        assert b >= mu + 1 and 2 <= n0 <= mu - 1
        self.mu, self.b, self.n0, self.N, self.mode = mu, b, n0, mu - n0, mode
        self.q = [b + 1 + i for i in range(mu - 1)]
        # derivative columns at b (two-sided), as integers piece^{(k)}: = (q-1)! U^{(k)}(b)
        self.D = []
        for q in self.q:
            row = []
            for k in range(n0 - 1):
                right = peval(dpiece(q, b, k), 0)
                left = peval(dpiece(q, b - 1, k), 1)
                assert right == left and right.denominator == 1, 'derivative at b is not two-sided'
                row.append(int(right))
            self.D.append(row)
        # control 'dupcol': with >= 2 derivative columns, the last one is replaced by the first; with a single
        # derivative column (n0 = 2), the first point column is replaced by it (see H()).
        self.dup_into_point = (mode == 'dupcol' and n0 - 1 == 1)
        if mode == 'dupcol' and n0 - 1 >= 2:
            for row in self.D:
                row[-1] = row[0]
        self._col = {}

    def col(self, c, u, W):
        key = (c, u, W)
        v = self._col.get(key)
        if v is None:
            v = [peval_scaled(piece(q, c), u, W, q - 1) for q in self.q]
            self._col[key] = v
        return v

    def H(self, c, us, W):
        """(det, scale): H(c + us/W) = det/scale, det an int, scale > 0."""
        R = self.mu - 1
        rows = []
        for i, q in enumerate(self.q):
            Wq = W ** (q - 1)
            rows.append([d * Wq for d in self.D[i]])
        for r in range(self.N):
            v = self.col(c[r], us[r], W)
            for i in range(R):
                rows[i].append(v[i])
        if self.dup_into_point:                   # control: first point column := derivative column 0
            for i, q in enumerate(self.q):
                rows[i][self.n0 - 1] = self.D[i][0] * W ** (q - 1)
        if self.mode == 'negcol':
            for i in range(R):
                rows[i][0] = -rows[i][0]
        det = int(flint.fmpz_mat(rows).det())
        scale = 1
        for q in self.q:
            scale *= factorial(q - 1) * W ** (q - 1)
        return det, scale


def frac_str(det, scale):
    g = gcd(det, scale)
    return f'{det // g}/{scale // g}'


def line(c, us, W, det, scale):
    return f'{",".join(map(str, c))}|{",".join(map(str, us))}|{W}|{frac_str(det, scale)}'


def run_item(mu, b, n0, secondary=True, mode='normal'):
    it = Item(mu, b, n0, mode)
    N = mu - n0
    ncells = 0
    h1 = hashlib.sha256()
    h2 = hashlib.sha256()
    pos = zero = neg = 0
    sec = {'pos': 0, 'zero': 0, 'neg': 0}
    exceptions = []
    unresolved = []
    negatives = []
    for c in cells(mu, b, n0):
        ncells += 1
        us, W = primary_point(c)
        assert in_cell(c, us, W)
        det, sc = it.H(c, us, W)
        h1.update((line(c, us, W, det, sc) + '\n').encode())
        if det > 0:
            pos += 1
        elif det < 0:
            neg += 1
            negatives.append({'cell': list(c), 'u': us, 'W': W, 'H': frac_str(det, sc)})
        else:
            zero += 1
            ex = {'cell': list(c), 'attempts': [{'u': us, 'W': W, 'sign': 0}]}
            resolved = False
            for a in range(1, MAX_FALLBACK + 1):
                us2, W2 = fallback_point(mu, b, n0, c, a)
                assert in_cell(c, us2, W2)
                d2, s2 = it.H(c, us2, W2)
                sg = (d2 > 0) - (d2 < 0)
                ex['attempts'].append({'u': us2, 'W': W2, 'sign': sg, 'H': frac_str(d2, s2)})
                if sg < 0:
                    neg += 1
                    negatives.append({'cell': list(c), 'u': us2, 'W': W2, 'H': frac_str(d2, s2)})
                if sg != 0:
                    resolved = sg > 0
                    break
            exceptions.append(ex)
            if not resolved:
                unresolved.append(list(c))
        if secondary:
            us, W = secondary_point(c)
            assert in_cell(c, us, W)
            det, sc = it.H(c, us, W)
            h2.update((line(c, us, W, det, sc) + '\n').encode())
            sec['pos' if det > 0 else 'neg' if det < 0 else 'zero'] += 1
            if det < 0:
                negatives.append({'cell': list(c), 'u': us, 'W': W, 'H': frac_str(det, sc), 'secondary': True})
    res = {'mu': mu, 'b': b, 'n0': n0, 'N': N, 'name': f'H^({mu},{b})_{n0 - 1}', 'cells': ncells,
           'cells_formula': cell_count_formula(N, n0), 'primary_positive': pos, 'primary_zero': zero,
           'primary_negative': neg, 'fallback_exceptions': exceptions, 'unresolved_cells': unresolved,
           'negative_values': negatives[:20], 'negative_count': len(negatives),
           'digest_primary': h1.hexdigest()}
    if secondary:
        res['secondary'] = sec
        res['digest_secondary'] = h2.hexdigest()
    res['pass'] = (len(unresolved) == 0 and len(negatives) == 0 and ncells == res['cells_formula'])
    return res


def run(r, theta, secondary=True, log=print):
    items = chain_items(r, theta)
    out = {'kind': '(C_ae,mu) gate of the a.e. chain (GLUING-AE Lemma 3.4, Corollary 5.1)', 'r': r,
           'theta': theta, 'item_list': [list(x) for x in items],
           'points': {'primary': 't_k = (k+1)*floor(64/(g+1))/64 per group of size g',
                      'secondary': 't_k = ((k+1)*floor(1000/(g+1))+3)/1024 per group (sanity, >= 0 required)',
                      'fallback': 'random.Random("mu,b,n0,cell,attempt"), g distinct numerators in 1..4095 over '
                                  '4096 per group, sorted; recorded explicitly'},
           'digest_line_format': 'c_1,..,c_N|u_1,..,u_N|W|num/den (H reduced), lexicographic cell order, '
                                 'newline-terminated, sha256',
           'items': []}
    allpass = True
    tot = 0
    for (mu, b, n0) in items:
        t0 = time.time()
        res = run_item(mu, b, n0, secondary)
        out['items'].append(res)
        allpass &= res['pass']
        tot += res['cells']
        flag = 'PASS' if res['pass'] else '*** FAIL ***'
        log(f'(C_ae) {res["name"]} N={res["N"]}: {flag} cells={res["cells"]} (formula {res["cells_formula"]}) '
            f'primary +{res["primary_positive"]} 0:{res["primary_zero"]} -:{res["primary_negative"]} '
            f'fallbacks={len(res["fallback_exceptions"])} unresolved={len(res["unresolved_cells"])} '
            f'secondary={res.get("secondary")} [{time.time() - t0:.1f}s]', flush=True)
        if res['negative_count']:
            log(f'*** NEGATIVE VALUE OF H: contradicts GLUING-AE Lemma 3.2 (inputs or program wrong): '
                f'{res["negative_values"][:3]}', flush=True)
    out['total_cells'] = tot
    out['pass'] = allpass
    return out


if __name__ == '__main__':
    r, theta = int(sys.argv[1]), int(sys.argv[2])
    fn = os.path.join(HERE, 'certs', f'cae_r{r}_t{theta}.json')
    if '--out' in sys.argv:
        fn = sys.argv[sys.argv.index('--out') + 1]
    t0 = time.time()
    res = run(r, theta, secondary='--no-secondary' not in sys.argv)
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'CAE gate (r={r}, theta={theta}): {len(res["items"])} items, {res["total_cells"]} cells: '
          f'{"ALL ITEMS PASS" if res["pass"] else "FAIL"} -> {os.path.relpath(fn, HERE)} '
          f'[{time.time() - t0:.1f}s]', flush=True)
    sys.exit(0 if res['pass'] else 1)
