"""Tamper tests: the checker must reject modified certificates."""
import json, subprocess, sys, copy
base = json.load(open('cert_m5_a7.json'))
tests = []
# 1. replace a subdivided top pattern's tree by a single leaf
t = copy.deepcopy(base); i = next(i for i, c in enumerate(t['tree']) if len(c) > 1)
t['tree'][i] = [-1]; tests.append(('split->leaf at top %d' % i, t))
# 2. drop one top-level pattern
t = copy.deepcopy(base); del t['tops'][5]; del t['tree'][5]; tests.append(('drop top 5', t))
# 3. wrong a (claim a=6 with a=7 tree)
t = copy.deepcopy(base); t['a'] = 6; t['D'] = 9
from itertools import combinations_with_replacement as cwr
t['tops'] = [list(x) for x in cwr(range(10), 5)]; t['tree'] = [[-1]] * len(t['tops'])
tests.append(('all-leaf a=6', t))
for name, t in tests:
    json.dump(t, open('tamper.json', 'w'))
    r = subprocess.run([sys.executable, 'check.py', 'tamper.json', '--part', '0/1'], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print('%-28s exit=%d  %s' % (name, r.returncode, out[-1][:140] if out else ''))
