r"""Run the exact 1-D chain items of chain.py (ECT W_k for k=2..m', N=1 Hermite on unit pieces, and the
fully confluent N>=2 Hermite reduction) for an explicit list of single levels (m',a').
Used to finish the (8,13) chain, whose first run (logs/chain_main.log) stopped after level (6,15).
Usage: python3 run_levels.py OUT.json m',a' [m',a' ...]"""
import sys, json, time
from chain import ect_item, hermite_1d_item, hermite_confluent_item

out = sys.argv[1]
levels = [tuple(map(int, s.split(','))) for s in sys.argv[2:]]
res = []
for (mp, ap) in levels:
    t0 = time.time()
    lev = {'level': [mp, ap], 'ECT': [], 'C_1d': [], 'C_confluent': []}
    for k in range(2, mp + 1):
        lev['ECT'].append(ect_item(k, ap))
    for n0 in range(3, mp):
        if mp - n0 == 1:
            lev['C_1d'].append(hermite_1d_item(mp, ap, n0))
        else:
            lev['C_confluent'].append(hermite_confluent_item(mp, ap, n0))
    lev['ECT_ok'] = all(e['ok'] for e in lev['ECT'])
    lev['C_1d_ok'] = all(e['ok'] for e in lev['C_1d'])
    lev['C_confluent_ok'] = all(e['ok'] for e in lev['C_confluent'])
    lev['seconds'] = round(time.time() - t0, 1)
    res.append(lev)
    json.dump(res, open(out, 'w'), indent=1)
    print(f"level ({mp},{ap}): ECT_ok={lev['ECT_ok']} [fail k: {[e['k'] for e in lev['ECT'] if not e['ok']]}] "
          f"C_1d_ok={lev['C_1d_ok']} C_confluent_ok={lev['C_confluent_ok']} [{lev['seconds']}s]", flush=True)
