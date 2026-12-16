"""Exact confirmation of float-search negatives: for each (m,a) record in the given JSONL files,
try every reported negative example (worst first) until an exact rational witness with
K_{m,a}(s) < 0 is produced.  Prints one JSON line per (m,a)."""
import sys, json
from fractions import Fraction as F
from simple_point import witnesses
from bsk import K_exact

for fn in sys.argv[1:]:
    for line in open(fn):
        line = line.strip()
        if not line.startswith('{'):
            continue
        d = json.loads(line)
        m, a = d['m'], d['a']
        out = {'m': m, 'a': a, 'float_gmin': d['gmin'], 'n_neg_patterns_float': d['n_neg_patterns']}
        wit = None
        cands = d.get('neg_examples', [])
        for (pat, best, u, mx) in cands:
            s = witnesses(m, a, tuple(pat), u)
            if s is not None:
                wit = (pat, best, s)
                break
        if wit:
            out['exact_witness_s'] = [str(x) for x in wit[2]]
            out['K'] = str(K_exact(m, a, wit[2]))
            out['K_float'] = float(K_exact(m, a, wit[2]))
            out['pattern'] = wit[0]
        else:
            out['exact_witness_s'] = None
        print(json.dumps(out), flush=True)
