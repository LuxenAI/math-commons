r"""Cross-checks of order10plus results against earlier, independently produced files (not proof steps).

X1  ECT certificates of this directory for (7,11), (8,13), (9,15), (10,17) vs ../order7plus/certs/
    chain_m7_a11.json, chain_m8_a13.json, chain_m9_a15_leafc.json, chain_m10_a17_leafc.json: for every ECT item,
    the same piece degrees and the same Bernstein split codes (produced there by ect.py from a Laplace
    expansion; here by Bareiss leading minors).
X2  S2 and S1 values of this directory for r = 7, 8, 9 vs ../order7plus/certs/strict_r{r}_t{theta}.json
    (S2_required_values, S1_values): exactly equal.
X3  The gate's evaluator (cae.Item) at the rational points recorded by GLUING-AE
    (../gluing-ae/checks/logs/cae_points_m5-9.json and cae_points_m10_a17.json): H > 0 at every recorded
    point whose chain is one of ours, every recorded point lies in its cell, and the recorded cells of each
    item are exactly our cells.

Usage: python3 -I -B crosscheck.py
"""
import sys, os, json
from fractions import Fraction
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cae

HERE = os.path.dirname(os.path.abspath(__file__))
O7 = os.path.join(HERE, '..', 'order7plus', 'certs')
GA = os.path.join(HERE, '..', 'gluing-ae', 'checks', 'logs')


def load(p):
    with open(p) as f:
        return json.load(f)


def main():
    ok_all = True
    # X1
    pairs = {(7, 11): 'chain_m7_a11.json', (8, 13): 'chain_m8_a13.json', (9, 15): 'chain_m9_a15_leafc.json',
             (10, 17): 'chain_m10_a17_leafc.json'}
    for (r, th), fn in pairs.items():
        mine = load(os.path.join(HERE, 'certs', f'ect_r{r}_t{th}.json'))
        theirs = [it for it in load(os.path.join(O7, fn))['items'] if it['item'] == 'ECT']
        same = len(mine['items']) == len(theirs)
        for a, b in zip(mine['items'], theirs):
            same &= (a['mu'], a['b'], a['leaves']) == (b['mu'], b['b'], b['leaves'])
            for wa, wb in zip(a['wronskians'], b['wronskians']):
                for pa, pb in zip(wa['pieces'], wb['pieces']):
                    same &= pa['degree'] == pb['degree'] and pa['bernstein_code'] == pb['bernstein_code']
        ok_all &= same
        print(f'X1 ECT ({r},{th}) vs order7plus/{fn}: {"SAME degrees, codes, leaves" if same else "*** DIFFERENT ***"}')
    # X2
    for (r, th) in [(7, 11), (8, 13), (9, 15)]:
        mine = load(os.path.join(HERE, 'certs', f's1s2_r{r}_t{th}.json'))
        theirs = load(os.path.join(O7, f'strict_r{r}_t{th}.json'))
        s2 = mine['S2_values_required'] == theirs['S2_required_values']
        s1 = mine['S1_values'] == theirs['S1_values']
        ok_all &= s2 and s1
        print(f'X2 S2/S1 ({r},{th}) vs order7plus/strict_r{r}_t{th}.json: S2 equal {s2}, S1 equal {s1}')
    # X3
    for fn in ['cae_points_m5-9.json', 'cae_points_m10_a17.json']:
        data = load(os.path.join(GA, fn))
        for chain, items in sorted(data.items()):
            r, th = map(int, chain.split(','))
            if (r, th) not in pairs:
                continue
            npts, good = 0, True
            for key, lst in sorted(items.items()):
                mu, b, n0 = map(int, key.split(','))
                it = cae.Item(mu, b, n0)
                ours = set(cae.cells(mu, b, n0))
                theirs = set(tuple(c) for c, _ in lst)
                good &= ours == theirs and len(lst) == len(theirs)
                for c, p in lst:
                    xs = [Fraction(v) for v in p]
                    W = 1
                    for x in xs:
                        W = W * x.denominator // gcd(W, x.denominator)
                    us = [int((x - ci) * W) for x, ci in zip(xs, c)]
                    good &= cae.in_cell(tuple(c), us, W) and all(Fraction(ci * W + u, W) == x for ci, u, x in zip(c, us, xs))
                    det, _ = it.H(tuple(c), us, W)
                    good &= det > 0
                    npts += 1
            ok_all &= good
            print(f'X3 gate evaluator at GLUING-AE points, chain ({r},{th}) [{fn}]: {npts} points, '
                  f'{"cells identical, all H > 0" if good else "*** MISMATCH ***"}')
    print(f'CROSSCHECK: {"ALL CONSISTENT" if ok_all else "*** INCONSISTENT ***"}')
    return ok_all


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
