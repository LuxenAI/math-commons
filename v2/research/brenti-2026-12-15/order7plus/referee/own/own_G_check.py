"""Referee check 6 (sanity for cited general lemmas at m = 7..9; not proof steps):
 (a) Lemma T: det[mu_{h+j-l}]_{l,j<m} > 0 for 0 <= h <= p-1, mu_i = M_p(i+1/2); = 0 at h = -1 and h = p.
 (b) L4 consequence: G_{p,k}(s) = det[M_p(k+1+j-s_l)] >= 0 at random exact ordered s (p = 1..9).
 (c) MS (3.1): G_{p,k}(s^sigma) = det[mu_{h+j-l}] with h = k+1/2-sigma, at the window choice of ADDENDUM 4.1.
 (d) Window index facts of ADDENDUM 4.1 for theta in {11,13,15}, theta-1 <= n <= theta+200.
"""
import os, random, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spl import M, det_frac

fails = 0


def chk(name, ok):
    global fails
    print("[%s] %s" % ("PASS" if ok else "FAIL", name), flush=True)
    fails += 0 if ok else 1


def toeplitz_det(p, m, h):
    mu = lambda i: M(p, Fr(2 * i + 1, 2))
    return det_frac([[mu(h + j - l) for j in range(m)] for l in range(m)])


ok = True
cnt = 0
for m in (7, 8, 9):
    for p in range(1, 21):
        for h in range(0, p):
            ok &= toeplitz_det(p, m, h) > 0
            cnt += 1
        ok &= toeplitz_det(p, m, -1) == 0 and toeplitz_det(p, m, p) == 0
chk("(a) Lemma T at m = 7,8,9, p <= 20: %d determinants > 0; controls h = -1, p give 0" % cnt, ok)

rng = random.Random(7)
ok = True
neg = 0
for _ in range(300):
    m = rng.choice((7, 8, 9))
    p = rng.randrange(1, 10)
    k = rng.randrange(-2, 12)
    den = rng.choice((2, 3, 8, 50))
    s = sorted(set(Fr(rng.randrange(-5 * den, 25 * den), den) for _ in range(m)))
    if len(s) < m:
        continue
    g = det_frac([[M(p, k + 1 + j - x) for j in range(m)] for x in s])
    ok &= g >= 0
chk("(b) G_{p,k}(s) >= 0 at 300 random exact ordered points, m in {7,8,9}, p <= 9", ok)

ok = True
cnt = 0
for th in (11, 13, 15):
    for n in range(th - 1, th + 12):
        p = n + 2 - th
        for k in range(0, n + 1):
            sig = Fr(min(k + 1, th)) - Fr(1, 2)
            h = k + Fr(1, 2) - sig
            for m in (7, 9):
                s = [sig + l for l in range(m)]
                g = det_frac([[M(p, k + 1 + j - x) for j in range(m)] for x in s])
                ok &= h.denominator == 1 and g == toeplitz_det(p, m, int(h)) and g > 0
                cnt += 1
chk("(c) G_{p,k}(s^sigma) = det[mu_{h+j-l}] > 0 at the window choice, %d cases" % cnt, ok)

ok = True
for th in (11, 13, 15):
    for n in range(th - 1, th + 201):
        p = n + 2 - th
        for k in range(0, n + 1):
            sig = Fr(min(k + 1, th)) - Fr(1, 2)
            h = k + Fr(1, 2) - sig
            ok &= Fr(1, 2) <= sig <= th - Fr(1, 2) and (sig - Fr(1, 2)).denominator == 1
            ok &= h.denominator == 1 and 0 <= h <= p - 1 and ((h == 0) == (k <= th - 1))
chk("(d) window: sigma in Sigma_theta, h integer, 0 <= h <= p-1, h = 0 iff k <= theta-1", ok)
print("OWN G CHECK: %s (%d failures)" % ("ALL PASS" if fails == 0 else "FAILURES", fails))
sys.exit(1 if fails else 0)
