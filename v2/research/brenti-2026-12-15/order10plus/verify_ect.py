r"""Second exact route for the ECT certificates of this directory: replay every item with check_ect() of
../order7plus/check_chain.py (imported unchanged; sha256 recorded in README.md).  That checker rebuilds the
B-spline pieces by Cox-de Boor over Q[t], the Wronskians by Bareiss over Q[t] separately for each k, and the
Bernstein coefficients by Fraction Taylor expansion, and replays the stored split codes; it shares no code
with ectc.py / bsp.py.  This wrapper additionally checks:
  * the item list is exactly (A_mu) = ECT(mu, theta + r - mu), mu = 2..r, with b >= mu+1;
  * every item claims pass, and the interior-knot records of ectc.py say equal and > 0
    (check_ect itself requires a positive first Bernstein coefficient at every interior left end,
    which is the exact knot value up to a positive factor).

Usage: python3 -I -B verify_ect.py certs/ect_r{r}_t{theta}.json
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'order7plus'))
import check_chain                                                     # noqa: E402


def main(fn):
    return check(json.load(open(fn)))


def check(cert):
    r, theta = cert['r'], cert['theta']
    want = [(mu, theta + r - mu) for mu in range(2, r + 1)]
    have = [(it['mu'], it['b']) for it in cert['items']]
    assert have == want, 'item list differs from (A_mu), mu = 2..r'
    assert all(b >= mu + 1 for mu, b in want)
    ok_all = True
    for it in cert['items']:
        t0 = time.time()
        if not it['pass']:
            print(f'ECT({it["mu"]},{it["b"]}): certificate says FAIL', flush=True)
            ok_all = False
            continue
        knots = all(p.get('knot_equal') and p.get('knot_sign') == 1
                    for w in it['wronskians'] for p in w['pieces'] if p['j'] >= 1)
        try:
            ok, msg = check_chain.check_ect(it)
        except (AssertionError, IndexError, KeyError) as e:
            ok, msg = False, f'malformed certificate ({type(e).__name__})'
        ok = ok and knots
        ok_all &= ok
        print(f'ECT({it["mu"]},{it["b"]}): {"OK" if ok else "REJECTED"} {msg} knots_recorded_ok={knots} '
              f'[{time.time() - t0:.1f}s]', flush=True)
    print(f'VERIFY ECT chain (r={r}, theta={theta}) with order7plus/check_chain.check_ect: '
          f'{"ALL ECT ITEMS VERIFIED" if ok_all else "NOT VERIFIED"}', flush=True)
    return ok_all


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
