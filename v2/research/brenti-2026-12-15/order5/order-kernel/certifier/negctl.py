"""Negative controls: the generator must fail for (m,a) where the hunter found exact negatives,
and the checker must reject a certificate whose tree is all leaves for such (m,a)."""
import sys, json, subprocess
from itertools import combinations_with_replacement
from gen import certify
for (m, a) in [(3, 3), (4, 4), (5, 5), (5, 6)]:
    try:
        certify(m, a, maxnodes=20000, maxdepth=10, verbose=False)
        print('NEGCTL PROBLEM: (%d,%d) certified!' % (m, a))
    except RuntimeError as e:
        print('(%d,%d) generator fails as expected: %s' % (m, a, str(e)[:120]))
    D = a + m - 2
    tops = [list(t) for t in combinations_with_replacement(range(D + 1), m)]
    fake = dict(m=m, a=a, D=D, tops=tops, tree=[[-1] for _ in tops])
    fn = 'fake_m%d_a%d.json' % (m, a)
    json.dump(fake, open(fn, 'w'))
    r = subprocess.run([sys.executable, 'check.py', fn], capture_output=True, text=True)
    print('   checker on all-leaf fake cert:', (r.stdout + r.stderr).strip()[:150])
