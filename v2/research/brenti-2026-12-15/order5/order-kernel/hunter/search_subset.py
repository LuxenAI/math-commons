"""float search (as search.py) on a random subset of admissible patterns. usage: m a N seed npat"""
import sys, json, time, random
import numpy as np
import search
from bsk import patterns
m, a, N, seed, npat = map(int, sys.argv[1:6])
pats = patterns(m, a)
random.Random(seed).shuffle(pats)
sub = pats[:npat]
search.patterns = lambda m_, a_: sub
t = time.time()
res, gmin = search.run(m, a, N, seed, 1)
neg = [r for r in res if r[1] < -1e-12]
print(json.dumps({'m': m, 'a': a, 'N': N, 'seed': seed, 'npatterns_sampled': len(sub), 'npatterns_total': len(pats),
                  'n_neg_patterns': len(neg), 'gmin': gmin[0], 'gmin_pattern': gmin[1], 'neg_examples': sorted(neg, key=lambda r: r[1])[:5], 'time': time.time() - t}))
