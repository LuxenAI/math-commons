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
import sys, os, re, json, hashlib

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


def replay_status(r, th, nitems):
    """(ok, mode) of the gate replay: either one log for all items, or K part logs whose item sets partition
    the items (cae_replay.py --part i/K)."""
    one = f'logs/cae_replay_r{r}_t{th}.log'
    if os.path.exists(os.path.join(HERE, one)):
        logs = [one]
    else:
        logs = sorted(f'logs/{f}' for f in os.listdir(os.path.join(HERE, 'logs'))
                      if re.fullmatch(rf'cae_replay_r{r}_t{th}_part\d+of\d+\.log', f))
    if not logs:
        return False, 'missing'
    ok, covered, mode = True, [], set()
    for p in logs:
        with open(os.path.join(HERE, p)) as f:
            final = [line for line in f if line.startswith('CAE REPLAY')]
        if not final or 'ALL ITEMS REPLAYED' not in final[-1]:
            return False, 'not replayed'
        line = final[-1]
        mode.add('flint' if 'det=flint' in line else 'bareiss')
        if 'primary points only' in line:
            mode.add('primary points only')
        m = re.search(r'items \[([0-9, ]*)\]', line)
        if len(logs) > 1:
            covered += [int(x) for x in m.group(1).split(',')] if m else []
        else:
            m2 = re.search(r'(\d+) of (\d+) items', line)
            covered += list(range(nitems)) if (m2 and m2.group(1) == m2.group(2) == str(nitems)) or not m2 else []
    ok = sorted(covered) == list(range(nitems))
    return ok, ', '.join(sorted(mode)) + (f'; {len(logs)} parts' if len(logs) > 1 else '')


def chain(r, th):
    thr = load(f'certs/threshold_r{r}.json')
    ect = load(f'certs/ect_r{r}_t{th}.json')
    gate = load(f'certs/cae_r{r}_t{th}.json')
    s12 = load(f'certs/s1s2_r{r}_t{th}.json')
    ver = last_line_has(f'logs/verify_ect_r{r}_t{th}.log', 'ALL ECT ITEMS VERIFIED')
    rep, rep_det = replay_status(r, th, len(gate['items']))
    if 'digest_secondary' not in gate['items'][0]:
        rep_det += '; gate run without secondary points'
    splits = sum(p.get('bernstein_code', '').count('1') for it in ect['items'] for w in it['wronskians']
                 for p in w['pieces'])
    fallbacks = sum(len(it['fallback_exceptions']) for it in gate['items'])
    negs = sum(it['negative_count'] for it in gate['items'])
    sec = ({k: sum(it['secondary'][k] for it in gate['items']) for k in ('pos', 'zero', 'neg')}
           if all('secondary' in it for it in gate['items']) else 'not computed')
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
