"""Random row triples a<b<c (c in [CLO,CHI]) with exact full column scans.
Usage: randtrip.py SEED CLO CHI TIME_BUDGET_SECONDS OUT.json"""
import sys, json, time, random
from dtab import table_rec
from rowscan import scan_rows
seed, clo, chi, budget, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
rng = random.Random(seed)
D = table_rec(chi)
t0 = time.time()
tot = neg = zer = 0; negs = []; recs = []; gbest = (2.0, None)
while time.time() - t0 < budget:
    c = rng.randint(clo, chi)
    a, b = sorted(rng.sample(range(2, c), 2))
    n, ng, z, bst, arg = scan_rows(D, a, b, c, negs)
    tot += n; neg += ng; zer += z
    recs.append([a, b, c, n, ng, z, bst, arg])
    if bst < gbest[0]: gbest = (bst, [[a, b, c], list(arg)])
res = dict(seed=seed, c_range=[clo, chi], row_triples=len(recs), minors_evaluated=tot, negative=neg,
           nontrivial_zero=zer, global_min_rel=gbest[0], global_argmin=gbest[1],
           negatives=[[list(r), list(cc), str(v)] for r, cc, v in negs], seconds=round(time.time()-t0, 1),
           per_triple=recs)
json.dump(res, open(out, "w"))
print(json.dumps({k: v for k, v in res.items() if k != "per_triple"}))
