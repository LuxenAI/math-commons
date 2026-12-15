#!/usr/bin/env python3
"""Negative controls and tamper tests for the order-6 certificate tools.

(N1) K_{6,7} has an exact negative value at the hunter's witness s = (4/3,3/2,5/3,11/6,2,13/6).
(N2) The generator does not close for (m,a) = (6,7) on the top pattern containing that witness,
     cells (1,1,1,1,2,2) (depth limit 10).  [The full (6,7) run is in logs/negctl_gen_m6_a7.txt.]
(N3) The checker rejects an all-leaf certificate for (6,7) and reports a negative minor.
(T1) Tampered copies of cert_m6_a8.json are rejected: the split of top [1,1,1,1,1,1] replaced
     by a single leaf; a top pattern dropped; a changed to 7; the first split code of top
     [0,1,1,1,1,1] changed from 0 to 1.
Run from this directory; uses check6.py / gen6.py via subprocess.
"""
import sys, json, subprocess, os
from fractions import Fraction as Fr
from itertools import combinations_with_replacement
from kexact import K

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, 'parts')


def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=HERE)
    out = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, out


w = [Fr(4, 3), Fr(3, 2), Fr(5, 3), Fr(11, 6), Fr(2), Fr(13, 6)]
v = K(6, 7, w)
print('N1: K_{6,7}(4/3,3/2,5/3,11/6,2,13/6) = %s (~%.4e) %s' % (v, float(v), 'NEGATIVE' if v < 0 else 'PROBLEM'))
v8 = K(6, 8, w)
print('    for comparison K_{6,8} at the same point = %s (~%.4e)' % (v8, float(v8)))

rc, out = run(['gen6.py', '6', '7', '--only', '1,1,1,1,2,2', '--maxdepth', '10', '--quiet',
               '--out', os.path.join(TMP, 'negctl_only.json')])
print('N2: generator (6,7) on top (1,1,1,1,2,2): rc=%d: %s' % (rc, out[-1][:220]))

tops = [list(t) for t in combinations_with_replacement(range(12), 6)]
fake = dict(m=6, a=7, D=11, tops=tops, tree=[[-1] for _ in tops])
fn = os.path.join(TMP, 'fake_m6_a7.json')
json.dump(fake, open(fn, 'w'))
rc, out = run(['check6.py', fn])
print('N3: checker on all-leaf (6,7) certificate: rc=%d: %s' % (rc, out[-1][:220]))

cert = json.load(open(os.path.join(HERE, 'cert_m6_a8.json')))
ti = cert['tops'].index([1, 1, 1, 1, 1, 1])
cases = []
c1 = json.loads(json.dumps(cert)); c1['tree'][ti] = [-1]; cases.append(('split->leaf at top [1]^6', c1))
c2 = json.loads(json.dumps(cert)); del c2['tops'][100]; del c2['tree'][100]; cases.append(('dropped top 100', c2))
c3 = json.loads(json.dumps(cert)); c3['a'] = 7; c3['D'] = 11; cases.append(('a changed to 7', c3))
# note: in top [1]^6 all positions form one group, so codes 0..5 there mean the same split;
# a meaningful code change is made in top [0,1,1,1,1,1], whose first split is at position 0.
ti2 = cert['tops'].index([0, 1, 1, 1, 1, 1])
c4 = json.loads(json.dumps(cert)); assert c4['tree'][ti2][0] == 0; c4['tree'][ti2][0] = 1
cases.append(('split code 0->1 at top [0,1^5]', c4))
for name, c in cases:
    fn = os.path.join(TMP, 'tamper.json')
    json.dump(c, open(fn, 'w'))
    # only the part containing the modified top is needed for the first and last case
    args = ['check6.py', fn]
    if name.startswith('split->leaf'):
        args += ['--part', '%d/%d' % (ti % 97, 97)]
    elif name.startswith('split code'):
        args += ['--part', '%d/%d' % (ti2 % 97, 97)]
    rc, out = run(args)
    print('T: %-32s rc=%d: %s' % (name, rc, (out[-1] if out else '')[:200]))

for fn in ('negctl_only.json', 'fake_m6_a7.json', 'tamper.json'):
    p = os.path.join(TMP, fn)
    if os.path.exists(p):
        os.remove(p)
