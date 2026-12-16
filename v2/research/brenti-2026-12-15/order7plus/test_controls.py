r"""Negative controls: every certifier and checker used here must REJECT false statements.

  E1  ect.py rejects ECT(6,7), ECT(7,10), ECT(8,12), ECT(5,6) (known Wronskian negatives; exact witness).
  H1  hermite.py rejects a (C) item whose orientation is flipped (H -> -H).
  H2  hermite.py rejects a synthetic sign-changing kernel det[g(x1), g(x2)], g = (4, (3(x - c) - 1)^2), and
      returns an exact negative value.
  C1  leafc.c reports negative minors for the flipped item and for the synthetic kernel.
  K1  check_chain.py rejects a doctored certificate claiming ECT(6,7).
  K2  check_chain.py rejects a (C) certificate with a missing top cell, and one with a truncated tree.
  K3  check_chain.py's minor census reports negative minors when one fixed column of F is negated.
Prints CONTROLS: ALL BEHAVE at the end if every control behaves.
"""
import sys, os, json, copy, subprocess
from fractions import Fraction
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import numpy as np
import flint
import ect, hermite, check_chain, run_leafc

ok_all = True


def report(name, ok, msg=''):
    global ok_all
    ok_all &= ok
    print(f'{name}: {"behaves" if ok else "DOES NOT BEHAVE"} {msg}', flush=True)


# E1
for (mu, b) in [(6, 7), (7, 10), (8, 12), (5, 6)]:
    r = ect.ect_item(mu, b)
    bad = [(w['k'], p['j'], p.get('min_scan_x'), p.get('min_scan_sign')) for w in r['wronskians']
           for p in w['pieces'] if not (p.get('bernstein_ok') and p.get('sturm_ok'))]
    neg = [x for x in bad if x[3] == -1]
    report(f'E1 ECT({mu},{b})', (not r['pass']) and len(neg) > 0, f'first exact negative (k, piece, x) = {neg[0][:3] if neg else None}')

# H1
it = hermite.HermiteItem(5, 7, 3)
it.G[0] = [-v for v in it.G[0]]
it._vec.clear(); it._cellpoly.clear()
r = hermite.certify_item(it, maxlevel=2)
report('H1 flipped H^(5,7)_2', not r['pass'], f'failure status {r["failures"][0]["status"] if r["failures"] else None}')


# H2
class Synthetic(hermite.HermiteItem):
    """N = 2, two components g = (1, (3t - 1)^2) on every cell (local t); det = 9 (t2-t1)(t1+t2-2/3) * 4."""
    def __init__(self):
        self.mu, self.b, self.n0, self.N, self.R, self.d = 4, 10, 2, 2, 2, 2
        self.G, self.P, self.kappa_sign, self.F = [[1, 0], [0, 1]], [], 1, []
        self._cellpoly, self._vec = {}, {}

    def cells(self):
        return [(10, 10)]

    def cell_polys(self, c):
        return [flint.fmpz_poly([4]), flint.fmpz_poly([1, -6, 9])]      # 4 and (3t-1)^2

    def H_exact(self, x):
        g = lambda y: (Fraction(4), (3 * (y - 10) - 1) ** 2)
        a, b = g(x[0]), g(x[1])
        return a[0] * b[1] - a[1] * b[0]


syn = Synthetic()
r = hermite.certify_item(syn, maxlevel=6)
wit = [f for f in r['failures'] if f.get('H_center_sign') == -1]
report('H2 synthetic sign-changing kernel', (not r['pass']) and len(wit) > 0,
       f'exact negative at {wit[0]["center"] if wit else None}, value {wit[0]["H_center"] if wit else None}')

# C1
def leafc_counts(R, Fint, groups):
    p = subprocess.run([run_leafc.LEAFC], input=run_leafc.job_text(R, Fint, groups), capture_output=True, text=True)
    return list(map(int, p.stdout.split()[1:]))


vecs = [list(v) for v in it.bern_vectors((8, 0, 0))]
cnt = leafc_counts(2, [], [(vecs, 2, 0)])
report('C1a leafc flipped item', cnt[2] > 0, f'counts {cnt}')
vecs = [list(v) for v in syn.bern_vectors((10, 0, 0))]
cnt = leafc_counts(2, [], [(vecs, 2, 0)])
report('C1b leafc synthetic', cnt[2] > 0, f'counts {cnt}')

# K1
cert = json.load(open(os.path.join(here, 'certs', 'chain_m6_a7.json')))
bad = [x for x in cert['items'] if x['item'] == 'ECT' and x['mu'] == 6][0]
doct = copy.deepcopy(bad)
doct['pass'] = True
try:
    okc, msg = check_chain.check_ect(doct)
except (AssertionError, IndexError) as e:
    okc, msg = False, f'malformed certificate ({type(e).__name__})'
report('K1a checker on doctored ECT(6,7) (pass flag flipped)', not okc, msg)
doct2 = copy.deepcopy(doct)
for w in doct2['wronskians']:
    for p in w['pieces']:
        p['bernstein_code'] = '0'
okc, msg = check_chain.check_ect(doct2)
report('K1b checker on doctored ECT(6,7) (all pieces claimed as single leaves)', not okc, msg)

# K2
cert = json.load(open(os.path.join(here, 'certs', 'chain_m6_a8.json')))
item = [x for x in cert['items'] if x['item'] == 'C' and x['mu'] == 6 and x['n0'] == 3][0]
d1 = copy.deepcopy(item)
d1['tops'] = d1['tops'][1:]
d1['trees'] = d1['trees'][1:]
try:
    okc, _ = check_chain.check_hermite(d1)
except AssertionError:
    okc = False
report('K2a checker on missing top cell', not okc)
d2 = copy.deepcopy(item)
d2['trees'][0] = [0]          # claims a split but supplies no children
try:
    okc, _ = check_chain.check_hermite(d2)
except (AssertionError, IndexError):
    okc = False
report('K2b checker on truncated tree', not okc)

# K3
fr_ = check_chain.FullRoute(5, 7, 3)
Fneg = [[-row[0]] + row[1:] for row in fr_.Fint]
cols = [(fr_.vectors((8, 0, 0)), 0), (fr_.vectors((9, 0, 0)), 1)]
vals, idx = check_chain.wedge_minors(Fneg, fr_.R, cols)
report('K3 checker census with negated F column', int(np.count_nonzero(vals < 0)) > 0 and int(np.count_nonzero(vals > 0)) == 0)

print('CONTROLS: ALL BEHAVE' if ok_all else 'CONTROLS: SOME CONTROL FAILED')
