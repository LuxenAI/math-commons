r"""Negative controls of the order10plus pipeline.  Every control must be REJECTED.

E  (ECT step, chain_ect.py/ectc.py): the chains (6,7), (7,10), (8,12) (and ECT(5,6)) must fail; the top item
   fails with an exact rational point where W_k < 0, recomputed by the independent evaluator.  K_{6,7} and
   K_{7,10} have recorded exact negative values (../order5/order-kernel/hunter/witnesses_final.json), so a
   correct pipeline must reject the first two; 12 < w(8) = 13 for the third.
G  (gate, cae.py): the (C_ae) items of the chain (6,7) all pass (as in GLUING-AE section 8, G1c): the chain is
   rejected through (A) only.  Synthetic controls: 'dupcol' (a duplicated derivative column, H == 0) must leave
   every cell unresolved; 'negcol' (one derivative column negated) must give negative values.
V  (second ECT route, verify_ect.py -> ../order7plus/check_chain.check_ect): a doctored certificate of the
   failing ECT(6,7) with its pass flag flipped must be rejected; a certificate with a missing stage must be
   rejected.
R  (gate replay, cae_replay.py): a gate certificate with one altered digest, and one with an item removed,
   must be rejected.

Usage: python3 -I -B controls.py   -> certs/controls.json
"""
import sys, os, json, copy, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_ect, cae, verify_ect, cae_replay, ectc

HERE = os.path.dirname(os.path.abspath(__file__))


def quiet(f, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            v = f(*a, **k)
        except AssertionError as e:
            v = ('assertion', str(e))
    return v, buf.getvalue()


def main():
    out = {'controls': []}
    allbehave = True

    def rec(name, rejected, detail):
        nonlocal allbehave
        allbehave &= rejected
        out['controls'].append({'name': name, 'rejected': rejected, 'detail': detail})
        print(f'{name}: {"REJECTED (as required)" if rejected else "*** NOT REJECTED ***"} {detail}', flush=True)

    # ---- E: ECT step on the failing chains
    for (r, theta) in [(6, 7), (7, 10), (8, 12)]:
        res, _ = quiet(chain_ect.run, r, theta, log=lambda *a, **k: None)
        top = res['items'][-1]
        wit = [p['witness'] for w in top['wronskians'] for p in w['pieces'] if not p['piece_ok'] and p.get('witness')]
        lower_pass = all(it['pass'] for it in res['items'][:-1])
        rej = (not res['pass']) and (not top['pass']) and bool(wit) and wit[0]['sign'] < 0
        rec(f'E chain ({r},{theta})', rej,
            {'top_item': f'ECT({top["mu"]},{top["b"]})', 'first_witness': wit[0] if wit else None,
             'failing_items': [f'ECT({it["mu"]},{it["b"]})' for it in res['items'] if not it['pass']],
             'lower_items_pass': lower_pass})
    it56 = ectc.ect_item(5, 6)
    w56 = [p['witness'] for w in it56['wronskians'] for p in w['pieces'] if not p['piece_ok'] and p.get('witness')]
    rec('E item ECT(5,6)', (not it56['pass']) and bool(w56) and w56[0]['sign'] < 0, {'first_witness': w56[0] if w56 else None})

    # ---- G: gate on (6,7) passes (the chain fails only through (A)); synthetic controls rejected
    g67, _ = quiet(cae.run, 6, 7, log=lambda *a, **k: None)
    out['gate_chain_6_7'] = {'pass': g67['pass'], 'items': len(g67['items']), 'cells': g67['total_cells']}
    print(f'G gate on the (C_ae) items of chain (6,7): pass={g67["pass"]} items={len(g67["items"])} '
          f'cells={g67["total_cells"]} (expected: pass; (6,7) is rejected through (A) only)', flush=True)
    allbehave &= g67['pass']
    for (mu, b, n0) in [(5, 7, 2), (6, 8, 3), (7, 11, 4)]:
        rz = cae.run_item(mu, b, n0, secondary=False, mode='dupcol')
        rec(f'G dupcol H^({mu},{b})_{n0 - 1}', (not rz['pass']) and len(rz['unresolved_cells']) == rz['cells']
            and rz['primary_positive'] == 0,
            {'cells': rz['cells'], 'unresolved': len(rz['unresolved_cells']), 'negative': rz['negative_count']})
        rn = cae.run_item(mu, b, n0, secondary=False, mode='negcol')
        rec(f'G negcol H^({mu},{b})_{n0 - 1}', (not rn['pass']) and rn['negative_count'] > 0,
            {'cells': rn['cells'], 'negative_values': rn['negative_count'], 'primary_positive': rn['primary_positive']})

    # ---- V: second ECT route rejects doctored certificates
    e67, _ = quiet(chain_ect.run, 6, 7, log=lambda *a, **k: None)
    doct = copy.deepcopy(e67)
    for it in doct['items']:
        it['pass'] = True
        for w in it['wronskians']:
            for p in w['pieces']:
                p['knot_equal'], p['knot_sign'] = True, 1
    v, txt = quiet(verify_ect.check, doct)
    rec('V doctored ECT(6,7) (pass flag flipped)', v is False or isinstance(v, tuple),
        {'checker_output_last_line': txt.strip().splitlines()[-1] if txt.strip() else repr(v)})
    e68, _ = quiet(chain_ect.run, 6, 8, log=lambda *a, **k: None)
    v_ok, _ = quiet(verify_ect.check, e68)
    miss = copy.deepcopy(e68)
    del miss['items'][2]
    v2, _ = quiet(verify_ect.check, miss)
    rec('V missing stage in a (6,8) certificate', v_ok is True and isinstance(v2, tuple),
        {'unaltered_certificate_verified': v_ok is True, 'altered': repr(v2)})

    # ---- R: gate replay rejects doctored certificates
    g7, _ = quiet(cae.run, 7, 11, log=lambda *a, **k: None)
    ok7, _ = quiet(cae_replay.replay, g7)
    d1 = copy.deepcopy(g7)
    d1['items'][5]['digest_primary'] = '0' * 64
    r1, _ = quiet(cae_replay.replay, d1)
    rec('R altered digest (chain (7,11))', ok7 is True and r1 is False, {'unaltered_replayed': ok7 is True})
    d2 = copy.deepcopy(g7)
    del d2['items'][3]
    d2['item_list'] = [x for i, x in enumerate(d2['item_list']) if i != 3]
    r2, _ = quiet(cae_replay.replay, d2)
    rec('R item removed (chain (7,11))', isinstance(r2, tuple) or r2 is False, {'result': repr(r2)})

    out['all_behave'] = bool(allbehave)
    return out


if __name__ == '__main__':
    res = main()
    fn = os.path.join(HERE, 'certs', 'controls.json')
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'CONTROLS: {"ALL BEHAVE" if res["all_behave"] else "*** SOME CONTROL NOT REJECTED ***"} '
          f'({len(res["controls"])} controls) -> certs/controls.json', flush=True)
    sys.exit(0 if res['all_behave'] else 1)
