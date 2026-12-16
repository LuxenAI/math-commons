r"""Choice of theta for the chain (r, theta): the smallest theta >= r+1 such that ECT(mu, theta + r - mu) holds
for every mu = 2..r.

Search (exact sampling, not a proof of positivity): for theta = r+1, r+2, ... the stages are sampled from the
top (mu = r) down, on the grid x = j + i/DEN of (0, b), with the exact piece polynomials of ectc.py evaluated in
flint fmpq.  A theta is rejected at the first sampled point with W_k(x) <= 0; that value is recomputed by the
independent evaluator ectc.W_indep (Cox-de Boor values, derivative formula, Fraction elimination) and stored:
it is an exact proof that ECT(mu, b) FAILS, hence that the chain (r, theta) cannot satisfy (A).
The first theta with no sampled failure in any stage is the candidate; chain_ect.py then certifies it (and
the pipeline moves to theta+1 if certification fails, which did not happen).

Usage: python3 -I -B threshold.py r [DEN]   ->  certs/threshold_r{r}.json
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ectc

HERE = os.path.dirname(os.path.abspath(__file__))


def search(r, den=64, theta_max=None, log=print):
    out = {'r': r, 'grid_denominator': den, 'rejected': [], 'candidate': None}
    theta = r + 1
    while theta_max is None or theta <= theta_max:
        t0 = time.time()
        failed = None
        sampled = []
        for mu in range(r, 1, -1):
            b = theta + r - mu
            res = ectc.sample_item(mu, b, den)
            sampled.append([mu, b])
            bad = [(k, x) for k, s, x in res if s <= 0]
            if bad:
                k, x = bad[0]
                val = ectc.W_indep(b, k, x)
                assert val <= 0, 'independent evaluator does not confirm the sampled failure'
                failed = {'theta': theta, 'mu': mu, 'b': b, 'k': k, 'x': str(x), 'W_k(x)': str(val),
                          'sign': (val > 0) - (val < 0), 'stages_sampled_top_down': sampled}
                break
        if failed:
            out['rejected'].append(failed)
            log(f'theta={theta}: REJECTED: ECT({failed["mu"]},{failed["b"]}) fails, W_{failed["k"]}'
                f'({failed["x"]}) {"< 0" if failed["sign"] < 0 else "= 0"} exactly [{time.time() - t0:.1f}s]', flush=True)
            theta += 1
            continue
        out['candidate'] = theta
        out['candidate_stages_sampled'] = sampled
        log(f'theta={theta}: candidate (no sampled failure in any stage mu = 2..{r}) [{time.time() - t0:.1f}s]',
            flush=True)
        break
    return out


if __name__ == '__main__':
    r = int(sys.argv[1])
    den = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    t0 = time.time()
    res = search(r, den)
    fn = os.path.join(HERE, 'certs', f'threshold_r{r}.json')
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'THRESHOLD r={r}: candidate theta = {res["candidate"]}; every theta in [{r + 1}, {res["candidate"] - 1}] '
          f'rejected with an exact failing Wronskian value -> {os.path.relpath(fn, HERE)} [{time.time() - t0:.1f}s]',
          flush=True)
