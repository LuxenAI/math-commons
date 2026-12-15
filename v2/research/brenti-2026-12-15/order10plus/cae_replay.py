r"""Independent replay of a (C_ae) gate certificate certs/cae_r{r}_t{theta}.json.

Shares no evaluation code with cae.py:
  * item list rebuilt from GLUING-AE Corollary 5.1 directly: mu = 3..r, b = theta + r - mu, n0 = 2..mu-1;
  * cells re-enumerated as the nondecreasing N-tuples of itertools.combinations_with_replacement over
    {b, ..., b+mu-2}, filtered by c_r <= b + n0 + r - 2 (lexicographic order, like cae.py);
  * points rebuilt from the rules stated in the certificate (own group-size code);
  * B-spline values by Cox-de Boor (bsp.M_cdb, no piece polynomials); derivative columns by the derivative
    formula M_q^{(k)}(b) = sum_nu (-1)^nu C(k,nu) M_{q-k}(b-nu) (bsp.dM_cdb), valid since q-k >= 2;
  * determinant: pure-Python fraction-free integer Bareiss (bsp.int_bareiss_det) after the positive row
    scaling s_i = (q_i-1)! W^{q_i-1}, which must make every entry an integer (checked); with --det flint the
    same integer matrix goes to flint fmpz_mat.det instead (used only where Bareiss is too slow; stated in
    the README).
For every cell the line "c|u|W|H" (H reduced) is recomputed; the sha256 of the lines must equal the
certificate's digest (primary and secondary), every recorded fallback attempt is recomputed, and the counts
and signs must agree.  Any H < 0 is reported loudly.

With --primary-only the secondary (sanity) points are not replayed; the gate itself uses only the primary points
(and recorded fallbacks), so this still re-decides every (C_ae) cell.

With --part i/K only the items of part i of a deterministic K-way split (balanced by cell count) are replayed; the
K part logs together cover every item.

Usage: python3 -I -B cae_replay.py certs/cae_r{r}_t{theta}.json [--det bareiss|flint] [--primary-only] [--part i/K]
"""
import sys, os, json, time, hashlib, random
from fractions import Fraction
from itertools import combinations_with_replacement
from math import factorial, gcd, comb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
from bsp import M_cdb, dM_cdb, int_bareiss_det


def item_list(r, theta):
    out = []
    for mu in range(3, r + 1):
        b = theta + r - mu
        for n0 in range(2, mu):
            out.append((mu, b, n0))
    return out


def cell_iter(mu, b, n0):
    N = mu - n0
    for c in combinations_with_replacement(range(b, b + mu - 1), N):
        if all(c[r - 1] <= b + n0 + r - 2 for r in range(1, N + 1)):
            yield c


def groups(c):
    out, i = [], 0
    while i < len(c):
        j = i
        while j + 1 < len(c) and c[j + 1] == c[i]:
            j += 1
        out.append(j - i + 1)
        i = j + 1
    return out


def pts(c, kind):
    us = []
    for g in groups(c):
        if kind == 'primary':
            us.extend((k + 1) * (64 // (g + 1)) for k in range(g))
        else:
            us.extend((k + 1) * (1000 // (g + 1)) + 3 for k in range(g))
    return us, (64 if kind == 'primary' else 1024)


class Rep:
    def __init__(self, mu, b, n0, det='bareiss'):
        self.mu, self.b, self.n0, self.N = mu, b, n0, mu - n0
        self.q = list(range(b + 1, b + mu))
        self.det = det
        self._d = {}
        self._c = {}

    def dercol(self, W):
        if W not in self._d:
            rows = []
            for q in self.q:
                s = factorial(q - 1) * W ** (q - 1)
                row = []
                for k in range(self.n0 - 1):
                    v = dM_cdb(q, k, self.b) * s
                    assert v.denominator == 1
                    row.append(v.numerator)
                rows.append(row)
            self._d[W] = rows
        return self._d[W]

    def col(self, x, W):
        key = (x, W)
        if key not in self._c:
            v = []
            for q in self.q:
                e = M_cdb(q, x) * factorial(q - 1) * W ** (q - 1)
                assert e.denominator == 1
                v.append(e.numerator)
            self._c[key] = v
        return self._c[key]

    def H(self, c, us, W):
        assert all(0 < u < W for u in us)
        assert all(not (c[i] == c[i - 1]) or us[i] > us[i - 1] for i in range(1, len(c)))
        D = self.dercol(W)
        cols = [self.col(Fraction(ci * W + u, W), W) for ci, u in zip(c, us)]
        A = [D[i] + [cl[i] for cl in cols] for i in range(self.mu - 1)]
        d = int(flint.fmpz_mat(A).det()) if self.det == 'flint' else int_bareiss_det(A)
        s = 1
        for q in self.q:
            s *= factorial(q - 1) * W ** (q - 1)
        g = gcd(d, s)
        return d, f'{d // g}/{s // g}'


def part_items(want, part, nparts):
    """Deterministic split of the items into nparts parts balanced by cell count (greedy, largest first);
    returns the set of item indices of part `part`."""
    load = [0] * nparts
    mine = set()
    sizes = [(comb(2 * (mu - n0) + n0 - 1, mu - n0) - comb(2 * (mu - n0) + n0 - 1, mu - n0 - 1), i)
             for i, (mu, b, n0) in enumerate(want)]
    for size, i in sorted(sizes, key=lambda x: (-x[0], x[1])):
        p = min(range(nparts), key=lambda q: (load[q], q))
        load[p] += size
        if p == part:
            mine.add(i)
    return mine


def main(fn, det='bareiss', primary_only=False, part=0, nparts=1):
    return replay(json.load(open(fn)), det, primary_only, part, nparts)


def replay(cert, det='bareiss', primary_only=False, part=0, nparts=1):
    r, theta = cert['r'], cert['theta']
    want = item_list(r, theta)
    have = [(it['mu'], it['b'], it['n0']) for it in cert['items']]
    assert have == want and cert['item_list'] == [list(x) for x in want], 'item list differs from Corollary 5.1'
    mine = part_items(want, part, nparts)
    allok = True
    tot = 0
    for idx, it in enumerate(cert['items']):
        if idx not in mine:
            continue
        t0 = time.time()
        mu, b, n0 = it['mu'], it['b'], it['n0']
        R = Rep(mu, b, n0, det)
        h1, h2 = hashlib.sha256(), hashlib.sha256()
        n = pos = 0
        sec = {'pos': 0, 'zero': 0, 'neg': 0}
        negs = 0
        zero_cells = []
        for c in cell_iter(mu, b, n0):
            n += 1
            us, W = pts(c, 'primary')
            d, hs = R.H(c, us, W)
            h1.update(f'{",".join(map(str, c))}|{",".join(map(str, us))}|{W}|{hs}\n'.encode())
            if d > 0:
                pos += 1
            elif d < 0:
                negs += 1
            else:
                zero_cells.append(list(c))
            if 'digest_secondary' in it and not primary_only:
                us, W = pts(c, 'secondary')
                d, hs = R.H(c, us, W)
                h2.update(f'{",".join(map(str, c))}|{",".join(map(str, us))}|{W}|{hs}\n'.encode())
                sec['pos' if d > 0 else 'neg' if d < 0 else 'zero'] += 1
                negs += d < 0
        # fallback attempts: recompute every recorded attempt; the last one must be > 0
        ex_ok = [e['cell'] for e in it['fallback_exceptions']] == zero_cells
        for e in it['fallback_exceptions']:
            c = tuple(e['cell'])
            for a_i, a in enumerate(e['attempts']):
                if a_i == 0:
                    continue
                rng = random.Random(f'{mu},{b},{n0},{",".join(map(str, c))},{a_i}')
                us = []
                for g in groups(c):
                    us += sorted(rng.sample(range(1, 4096), g))
                ex_ok &= (us == a['u'] and a['W'] == 4096)
                d, hs = R.H(c, a['u'], a['W'])
                ex_ok &= (hs == a['H']) and ((d > 0) - (d < 0) == a['sign'])
            ex_ok &= e['attempts'][-1]['sign'] == 1
        ok = (n == it['cells'] == it['cells_formula'] == comb(2 * (mu - n0) + n0 - 1, mu - n0)
              - comb(2 * (mu - n0) + n0 - 1, mu - n0 - 1)
              and h1.hexdigest() == it['digest_primary'] and pos == it['primary_positive']
              and len(zero_cells) == it['primary_zero'] and negs == 0 and ex_ok and it['pass'])
        if 'digest_secondary' in it and not primary_only:
            ok &= (h2.hexdigest() == it['digest_secondary'] and sec == it['secondary'])
        allok &= ok
        tot += n
        print(f'replay {it["name"]}: {"OK" if ok else "*** MISMATCH/FAIL ***"} cells={n} positive={pos} '
              f'zero={len(zero_cells)} negative={negs} '
              f'secondary={sec if "digest_secondary" in it and not primary_only else "not replayed"} '
              f'[{time.time() - t0:.1f}s]', flush=True)
        if negs:
            print('*** NEGATIVE VALUE OF H: contradicts GLUING-AE Lemma 3.2 ***', flush=True)
    print(f'CAE REPLAY (r={r}, theta={theta}, det={det}'
          f'{", primary points only (secondary sanity points not replayed)" if primary_only else ""}'
          f'{f", part {part}/{nparts}: items {sorted(mine)}" if nparts > 1 else ""}): '
          f'{len(mine)} of {len(cert["items"])} items, {tot} cells: '
          f'{"ALL ITEMS REPLAYED" if allok else "NOT REPLAYED"}', flush=True)
    return allok


if __name__ == '__main__':
    det = sys.argv[sys.argv.index('--det') + 1] if '--det' in sys.argv else 'bareiss'
    part, nparts = (map(int, sys.argv[sys.argv.index('--part') + 1].split('/')) if '--part' in sys.argv
                    else (0, 1))
    sys.exit(0 if main(sys.argv[1], det, '--primary-only' in sys.argv, part, nparts) else 1)
