r"""Collect the per-chain results into certs/summary.json (deterministic: no timings) and print a table.

For each chain (r, theta) listed on the command line it reads
  certs/threshold_r{r}.json, certs/ect_r{r}_t{theta}.json, certs/cae_r{r}_t{theta}.json,
  certs/s1s2_r{r}_t{theta}.json, logs/verify_ect_r{r}_t{theta}.log, logs/cae_replay_r{r}_t{theta}.log
and records whether every finite input of GLUING-AE Theorem 7.3 for (r, theta) is certified:
  theta is the threshold candidate and >= r+1;  (A_mu), mu = 2..r: ECT certificate passes and the second route
  verifies it;  (C_ae,mu), mu = 3..r: gate passes (one exact H > 0 per cell, no negative value anywhere) and the
  independent replay reproduces it;  S2(r,theta): all required D_m(n,k) > 0.  (S1 is a cross-check only.)

Usage: python3 -I -B summarize.py 7:11 8:13 ...
"""
import sys, os, json, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(p):
    with open(os.path.join(HERE, p)) as f:
        return json.load(f)


def last_line_has(p, s):
    fn = os.path.join(HERE, p)
    if not os.path.exists(fn):
        return False
    with open(fn) as f:
        return any(s in line for line in f)


def chain(r, th):
    thr = load(f'certs/threshold_r{r}.json')
    ect = load(f'certs/ect_r{r}_t{th}.json')
    gate = load(f'certs/cae_r{r}_t{th}.json')
    s12 = load(f'certs/s1s2_r{r}_t{th}.json')
    ver = last_line_has(f'logs/verify_ect_r{r}_t{th}.log', 'ALL ECT ITEMS VERIFIED')
    rep = last_line_has(f'logs/cae_replay_r{r}_t{th}.log', 'ALL ITEMS REPLAYED')
    rep_det = 'flint' if last_line_has(f'logs/cae_replay_r{r}_t{th}.log', 'det=flint') else 'bareiss'
    if last_line_has(f'logs/cae_replay_r{r}_t{th}.log', 'primary points only'):
        rep_det += ', primary points only'
    splits = sum(p.get('bernstein_code', '').count('1') for it in ect['items'] for w in it['wronskians']
                 for p in w['pieces'])
    fallbacks = sum(len(it['fallback_exceptions']) for it in gate['items'])
    negs = sum(it['negative_count'] for it in gate['items'])
    sec = {k: sum(it['secondary'][k] for it in gate['items']) for k in ('pos', 'zero', 'neg')}
    A_ok = ect['pass'] and ver and [(it['mu'], it['b']) for it in ect['items']] == \
        [(mu, th + r - mu) for mu in range(2, r + 1)]
    C_ok = gate['pass'] and rep and negs == 0
    S2_ok = s12['pass_S2']
    res = {
        'r': r, 'theta': th, 'theta_ge_r_plus_1': th >= r + 1,
        'theta_is_threshold_candidate': thr['candidate'] == th,
        'theta_rejected': [{k: v for k, v in x.items() if k != 'stages_sampled_top_down'} for x in thr['rejected']],
        'A': {'items': len(ect['items']), 'wronskians': sum(len(it['wronskians']) for it in ect['items']),
              'bernstein_leaves': sum(it['leaves'] for it in ect['items']), 'splits': splits,
              'max_degree': max(p['degree'] for it in ect['items'] for w in it['wronskians'] for p in w['pieces']),
              'certifier_pass': ect['pass'], 'second_route_check_chain_verified': ver, 'certified': A_ok},
        'C_ae': {'items': len(gate['items']), 'cells': gate['total_cells'],
                 'primary_zero_values': sum(it['primary_zero'] for it in gate['items']), 'fallback_cells': fallbacks,
                 'negative_values': negs, 'secondary_points': sec, 'gate_pass': gate['pass'],
                 'independent_replay': rep, 'replay_determinant': rep_det, 'certified': C_ok},
        'S2': {'required_values': s12['S2_count_required'], 'all_positive': s12['S2_required_all_positive'],
               'margin_nmax': s12['S2_margin_nmax'], 'margin_values': s12['S2_count_margin'],
               'margin_all_positive': s12['S2_margin_all_positive'], 'certified': S2_ok},
        'S1_crosscheck': {'values': s12['S1_count'], 'all_positive': s12['S1_all_positive'],
                          'triangular_product_ok': s12['S1_last_equals_triangular_product']},
        'window_guard_ok': s12['window_guard_ok'],
        'files_sha256': {p: sha(os.path.join(HERE, p)) for p in
                         [f'certs/threshold_r{r}.json', f'certs/ect_r{r}_t{th}.json', f'certs/cae_r{r}_t{th}.json',
                          f'certs/s1s2_r{r}_t{th}.json']},
    }
    res['all_finite_inputs_of_theorem_7_3_certified'] = bool(
        A_ok and C_ok and S2_ok and th >= r + 1 and thr['candidate'] == th)
    return res


def main(args):
    out = {'status': 'unverified; same operator; no Lean; not reviewed by a different GitHub owner',
           'theorem': 'GLUING-AE Theorem 7.3 (sha256 fe475b76...11e5a): (A_mu) mu=2..r, (C_ae,mu) mu=3..r, S2(r,theta) '
                      '=> every minor of E of order <= r is >= 0, > 0 iff admissible',
           'chains': []}
    for a in args:
        r, th = map(int, a.split(':'))
        c = chain(r, th)
        out['chains'].append(c)
        print(f'r={r:2d} theta={th}: theta=threshold {c["theta_is_threshold_candidate"]} '
              f'(rejected {[x["theta"] for x in c["theta_rejected"]]}); '
              f'A {c["A"]["items"]} items/{c["A"]["wronskians"]} W/{c["A"]["bernstein_leaves"]} leaves, '
              f'splits {c["A"]["splits"]}, 2nd route {c["A"]["second_route_check_chain_verified"]}; '
              f'C_ae {c["C_ae"]["items"]} items/{c["C_ae"]["cells"]} cells, zeros {c["C_ae"]["primary_zero_values"]}, '
              f'neg {c["C_ae"]["negative_values"]}, replay {c["C_ae"]["independent_replay"]} ({c["C_ae"]["replay_determinant"]}); '
              f'S2 {c["S2"]["required_values"]} > 0 {c["S2"]["all_positive"]} (margin to n<={c["S2"]["margin_nmax"]}: '
              f'{c["S2"]["margin_all_positive"]}); S1 {c["S1_crosscheck"]["all_positive"]} => '
              f'{"ALL FINITE INPUTS CERTIFIED" if c["all_finite_inputs_of_theorem_7_3_certified"] else "NOT CERTIFIED"}',
              flush=True)
    with open(os.path.join(HERE, 'certs', 'summary.json'), 'w') as f:
        json.dump(out, f, sort_keys=True, indent=1)
        f.write('\n')
    return all(c['all_finite_inputs_of_theorem_7_3_certified'] for c in out['chains'])


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:]) else 1)
