r"""Collect the machine-readable results of this stress run into logs/summary.json (paths relative to
this directory).  Pure bookkeeping: no new mathematics is computed here."""
import json, os, re
L = 'logs'


def j(name):
    p = os.path.join(L, name)
    return json.load(open(p)) if os.path.exists(p) else None


def chain_levels():
    """(chain (m,a)) -> list of (level, ECT_ok, failing k, C_1d_ok, C_confluent_ok) from every chain run."""
    out = {}
    for name in ('chain_small.json', 'chain_main.json'):
        for r in j(name) or []:
            out[(r['m'], r['a'])] = [(tuple(l['level']), l['ECT_ok'], [e['k'] for e in l['ECT'] if not e['ok']],
                                      l['C_1d_ok'], l['C_confluent_ok']) for l in r['levels']]
    lv = {}
    for name in ('chain_813_top.json', 'chain_813_rest.json'):
        for l in j(name) or []:
            lv[tuple(l['level'])] = (tuple(l['level']), l['ECT_ok'], [e['k'] for e in l['ECT'] if not e['ok']],
                                     l['C_1d_ok'], l['C_confluent_ok'])
    want = [(8 - t, 13 + t) for t in range(7)]
    if all(w in lv for w in want):
        out[(8, 13)] = [lv[w] for w in want]
    return out


S = {}
S['item1_plucker'] = open(os.path.join(L, 't1_plucker.log')).read().strip().splitlines()[-1]
S['item2_step2'] = open(os.path.join(L, 't2_step2.log')).read().strip().splitlines()[-1]
S['item2_step4'] = open(os.path.join(L, 't9_step4.log')).read().strip().splitlines()[-1]
S['item3_leadterm'] = open(os.path.join(L, 't3_leadterm.log')).read().strip().splitlines()[-1]
ch = chain_levels()
S['chains_1d_exact'] = {f'{k[0]},{k[1]}': [{'level': list(v[0]), 'ECT_ok': v[1], 'ECT_fail_k': v[2], 'C_N1_ok': v[3],
                                             'C_confluent_ok': v[4]} for v in vals] for k, vals in sorted(ch.items())}
nc = j('neg_controls.json')
S['item4_negative_controls'] = [{'m': w['m'], 'a': w['a'], 'source': w['source'], 'K_negative': w['K_negative'],
                                 'n0': w['n0_below_a'], 'N': w['N_beyond_a'],
                                 'failing': [(f['k'], f['x'], f['W_k_float']) for f in w['failing_hypotheses_found']]}
                                for w in nc['witnesses']]
S['item4_all_consistent'] = nc['all_consistent']
cs = {}
for name in ('c_pos.json', 'c_sharp.json'):
    d = j(name)
    for it in d['items']:
        cs[f"{it['level']} n0={it['n0']}"] = {'seed': d['seed'], 'samples': it['samples'], 'nonpositive': it['nonpositive_found']}
S['C_multivariable_sampling'] = cs
fa = {}
for name in ('c_faces_A.json', 'c_faces_B.json'):
    for it in j(name):
        fa[f"{it['level']} n0={it['n0']}"] = {'face_samples': sum(x['samples'] for x in it['faces']),
                                               'face_nonpositive': sum(x['nonpositive'] for x in it['faces']),
                                               'lattice_points': it['lattice']['points'], 'lattice_step': it['lattice']['step'],
                                               'lattice_nonpositive': it['lattice']['nonpositive']}
S['C_faces_and_lattice'] = fa
S['bernstein_1d_crosscheck'] = {}
for name in ('t5_bernstein_57_68.json', 't5_bernstein_711.json', 't5_bernstein_813.json'):
    d = j(name)
    if d:
        for o in d:
            key = f"{o['chain'][0]},{o['chain'][1]}"
            S['bernstein_1d_crosscheck'].setdefault(key, {'items': 0, 'all_ok': True})
            S['bernstein_1d_crosscheck'][key]['items'] += 1
            S['bernstein_1d_crosscheck'][key]['all_ok'] &= o['bernstein_ok']
S['direct_conclusion_sampling'] = [{k: r[k] for k in ('m', 'a', 'seed', 'tested_in_omega_open', 'K_nonpositive')}
                                   for name in ('t7_direct.json', 't7_direct_seed777.json') for r in (j(name) or [])]
S['top_wronskian_margin'] = j('t6_margin.json')
S['sharp_m9_m10_grid'] = [{'m': r['m'], 'a': r['a'], 'grid': r['grid'],
                           'by_k': [(i['k'], i['nonpositive'], i['min_ratio_float']) for i in r['items']]}
                          for r in (j('sharp_910.json') or [])]
S['necessity_H_search_negative_levels'] = [(r['m'], r['a'], r['n0'], r['samples'], r['H_negative_found'])
                                           for r in j('t8_necessity.json')]
sx = os.path.join(L, 'sympy_xcheck.log')
S['sympy_crosscheck'] = open(sx).read().strip().splitlines() if os.path.exists(sx) else None
json.dump(S, open(os.path.join(L, 'summary.json'), 'w'), indent=1)
print(json.dumps({k: (v if k in ('item1_plucker', 'item2_step2', 'item2_step4', 'item3_leadterm', 'item4_all_consistent') else '...')
                  for k, v in S.items()}, indent=1))
