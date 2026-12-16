r"""Direct exact test of the CONCLUSION of Theorem G: K_{m,a}(s) > 0 for s in Omega°_{m,a}.
Structured sampling (exact rationals, exact determinant):
  'uniform'   sequential uniform in Omega° with a random number n0 of below-points
  'clu_a'     n0 points at a - h*tau (h = 10^-1..10^-6), N beyond-points random     (Step 3 regime)
  'clu_y'     all m points clustered at a random y in (0,a)                        (Wronskian regime)
  'clu_y_x'   a cluster of n0 points at random y < a plus N random beyond-points
  'hug_ub'    random config, then several s_l pushed to within eps of a+l
  'knots'     points within eps of integer knots (both sides), beyond-points included
  'tiny0'     s_0 within eps of 0
Usage: python3 t7_direct.py OUT.json SEED NSAMP m,a [m,a ...]"""
import sys, json, random, time
from fractions import Fraction as F
from bsp import K


def in_omega_open(s, m, a):
    if len(s) != m or not (s[0] > 0 and all(s[l] < s[l + 1] for l in range(m - 1))):
        return False
    if not all(s[l] < a + l for l in range(m)):
        return False
    return not any(sl == a + t for sl in s for t in range(m))


def rq(lo, hi):
    den = random.choice([97, 1009, 100003])
    return lo + (hi - lo) * F(random.randint(1, den - 1), den)


def beyond(a, n0, N):
    xs, lo = [], F(a)
    for r in range(1, N + 1):
        hi = F(a + n0 + r - 1)
        x = rq(lo, hi)
        while x.denominator == 1:
            x = rq(lo, hi)
        xs.append(x); lo = x
    return xs


def sample(m, a, mode):
    n0 = random.randint(1, m)
    N = m - n0
    if mode == 'uniform':
        qs = sorted(rq(F(0), F(a)) for _ in range(n0))
        return qs + beyond(a, n0, N)
    if mode == 'clu_a':
        n0 = random.randint(1, m - 1); N = m - n0
        h = F(1, 10 ** random.randint(1, 6))
        taus = sorted(random.sample(range(1, 40), n0), reverse=True)
        return [a - h * F(t, 7) for t in taus] + beyond(a, n0, N)
    if mode == 'clu_y':
        y = rq(F(0), F(a)); h = F(1, 10 ** random.randint(1, 5))
        return [y + h * F(t, 7) for t in sorted(random.sample(range(-20, 20), m))]
    if mode == 'clu_y_x':
        n0 = random.randint(1, m - 1); N = m - n0
        y = rq(F(0), F(a)); h = F(1, 10 ** random.randint(1, 5))
        return [y + h * F(t, 7) for t in sorted(random.sample(range(-20, 20), n0))] + beyond(a, n0, N)
    if mode == 'hug_ub':
        n0 = random.randint(1, m); N = m - n0
        qs = sorted(rq(F(0), F(a)) for _ in range(n0))
        s = qs + beyond(a, n0, N)
        eps = F(1, 10 ** random.randint(1, 6))
        for l in random.sample(range(m), random.randint(1, m)):
            s[l] = a + l - eps * F(random.randint(1, 9), 10) * (m - l)
        return sorted(s)
    if mode == 'knots':
        n0 = random.randint(1, m); N = m - n0
        eps = F(1, 10 ** random.randint(1, 6))
        qs = sorted(random.randint(1, a - 1) + random.choice([-1, 1]) * eps * F(random.randint(1, 9), 10) for _ in range(n0))
        xs = beyond(a, n0, N)
        xs = [x if random.random() < .5 else (int(x) + eps * F(random.randint(1, 9), 10) if random.random() < .5 else int(x) + 1 - eps * F(random.randint(1, 9), 10)) for x in xs]
        return sorted(qs + xs)
    if mode == 'tiny0':
        s = sample(m, a, 'uniform')
        s[0] = F(1, 10 ** random.randint(2, 8))
        return sorted(s)
    raise ValueError(mode)


if __name__ == '__main__':
    out, seed, nsamp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    random.seed(seed)
    pairs = [tuple(map(int, s.split(','))) for s in sys.argv[4:]]
    modes = ['uniform', 'clu_a', 'clu_y', 'clu_y_x', 'hug_ub', 'knots', 'tiny0']
    rep = []
    for (m, a) in pairs:
        t0 = time.time()
        cnt = {md: 0 for md in modes}; bad = []; rejected = 0
        for it in range(nsamp):
            md = modes[it % len(modes)]
            s = sample(m, a, md)
            if not in_omega_open(s, m, a):
                rejected += 1; continue
            v = K(m, a, s)
            cnt[md] += 1
            if v <= 0:
                bad.append({'s': [str(x) for x in s], 'K': str(v), 'mode': md})
        r = {'m': m, 'a': a, 'seed': seed, 'tested_in_omega_open': sum(cnt.values()), 'per_mode': cnt,
             'rejected_outside_omega_open': rejected, 'K_nonpositive': len(bad), 'examples': bad[:10],
             'seconds': round(time.time() - t0, 1)}
        rep.append(r)
        print(r['m'], r['a'], 'tested', r['tested_in_omega_open'], 'K<=0:', len(bad), r['per_mode'], r['seconds'], 's', flush=True)
        json.dump(rep, open(out, 'w'), indent=1)
