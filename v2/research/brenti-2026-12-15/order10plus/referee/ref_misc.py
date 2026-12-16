#!/usr/bin/env python3
"""Referee sanity checks (not proof steps): L4 / G >= 0 samples, the Lemma 2.3 (S_ae) expansion identity,
K_{m,theta} at random points of Omega (sign only as a sanity check of G_ae), and a direct exact census of every
minor of order rho in {8,9,10,11} of (E(a,b))_{0<=a,b<=rho+3} (orders the addendum's census does not enumerate
for rho = 8, 9), with admissibility tested directly as b_s <= a_s.
Exact arithmetic only. Usage: python3 -I -B ref_misc.py"""
import sys, random, itertools, time
from fractions import Fraction
from math import comb, factorial
import flint

FAILS = []


def check(tag, cond, msg=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + (": " + msg if msg else ""), flush=True)
    if not cond:
        FAILS.append(tag)


def M(q, x):
    x = Fraction(x)
    s = Fraction(0)
    for i in range(q + 1):
        y = x - i
        t = (1 if y >= 0 else 0) if q == 1 else (y ** (q - 1) if y > 0 else 0)
        s += (-1) ** i * comb(q, i) * t
    return s / factorial(q - 1)


def det(mat):
    m = flint.fmpq_mat([[flint.fmpq(v.numerator, v.denominator) for v in row] for row in mat]).det()
    return Fraction(int(m.p), int(m.q))


rng = random.Random("referee-misc")
# L4: G_{p,k}(s) >= 0 at random ordered rational s (some on half-integers / integers)
n = 0
neg = 0
pos = 0
for _ in range(300):
    m = rng.choice([1, 2, 3, 5, 8, 10, 12, 14])
    p = rng.randrange(1, 12)
    k = rng.randrange(0, 30)
    base = rng.randrange(0, 40)
    pts = sorted(set(Fraction(base * 8 + rng.randrange(0, 8 * (m + p + 2)), 8) for _ in range(3 * m)))
    if len(pts) < m:
        continue
    s = sorted(rng.sample(pts, m))
    G = det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
    n += 1
    neg += G < 0
    pos += G > 0
check("L4 sample", neg == 0, f"{n} values G_(p,k)(s) at random ordered points with denominators 8 (p<=11, m<=14): none < 0 ({pos} > 0)")

# S_ae identity: K_{m,a}(s,t) = M_{a+m-1}(t) K_{m-1,a}(s) for t in (a+m-2, a+m-1), s in Omega_{m-1,a}
okid = True
nid = 0
for (r, th) in [(10, 17), (14, 26)]:
    for _ in range(20):
        m = rng.randrange(2, r + 1)
        s = []
        lo = Fraction(0)
        for l in range(m - 1):
            hi = th + l
            v = lo + (Fraction(hi) - lo) * Fraction(rng.randrange(1, 64), 64) / 2
            if v <= lo:
                v = lo + Fraction(1, 128)
            s.append(v)
            lo = v
        if not all(s[l] < th + l for l in range(m - 1)):
            continue
        t = th + m - 2 + Fraction(rng.randrange(1, 64), 64)
        Km = det([[M(th + i, x) for x in s + [t]] for i in range(m)])
        Km1 = det([[M(th + i, x) for x in s] for i in range(m - 1)]) if m > 1 else Fraction(1)
        okid &= Km == M(th + m - 1, t) * Km1 and M(th + m - 1, t) > 0
        nid += 1
check("S_ae identity", okid, f"{nid} cases: K_(m,theta)(s,t) = M_(theta+m-1)(t) K_(m-1,theta)(s) exactly, t in (theta+m-2, theta+m-1)")

# K_{m,theta} at random points of Omega_{m,theta} (generic): sign > 0 expected under G_ae (sanity only)
cnt = 0
bad = 0
for (r, th) in [(10, 17), (12, 22), (14, 26)]:
    for _ in range(30):
        m = rng.randrange(1, r + 1)
        while True:
            s = sorted(Fraction(rng.randrange(1, 64 * (th + m - 1)), 64) + Fraction(rng.randrange(1, 32), 2048) for _ in range(m))
            if len(set(s)) == m and all(0 < s[l] < th + l for l in range(m)):
                break
        K = det([[M(th + i, x) for x in s] for i in range(m)])
        cnt += 1
        bad += K <= 0
check("K generic", bad == 0, f"{cnt} random points of Omega_(m,theta) (r=10,12,14): K > 0 (sanity only; G_ae says nothing at a fixed point)")

# Direct census: orders 8..11 on the window {0..rho+3}
N = 20
E = [[sum((-1) ** j * comb(n + 2, j) * (k + 1 - j) ** (n + 1) for j in range(k + 1)) if k <= n else 0
      for k in range(N)] for n in range(N)]
for rho in (8, 9, 10, 11):
    t0 = time.time()
    W = list(range(rho + 4))
    subs = list(itertools.combinations(W, rho))
    adm_pos = adm_bad = in_zero = in_bad = 0
    for al in subs:
        rows = [E[a] for a in al]
        for be in subs:
            d = flint.fmpz_mat([[row[b] for b in be] for row in rows]).det()
            if all(be[i] <= al[i] for i in range(rho)):
                if d > 0:
                    adm_pos += 1
                else:
                    adm_bad += 1
            else:
                if d == 0:
                    in_zero += 1
                else:
                    in_bad += 1
    tot = len(subs) ** 2
    check(f"census rho={rho}", adm_bad == 0 and in_bad == 0 and adm_pos + in_zero == tot,
          f"every {rho}x{rho} minor of (E(a,b))_(0<=a,b<={rho+3}) by direct flint det: {tot} minors, {adm_pos} admissible all > 0, "
          f"{in_zero} inadmissible all = 0 [{time.time() - t0:.0f}s]")

print("REF MISC: " + ("ALL PASS" if not FAILS else "FAILURES: " + ", ".join(FAILS)))
sys.exit(1 if FAILS else 0)
