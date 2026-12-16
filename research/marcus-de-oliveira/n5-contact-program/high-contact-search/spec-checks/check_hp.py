#!/usr/bin/env python3
"""High-precision (mpmath, 60 digits) and floating-point sanity checks of SPEC.md.

Run:  nice -n 10 python3 -I -B check_hp.py
Labels: HP60 (60-digit arithmetic on an exactly-unitary-to-60-digits U), NUMERIC (binary64),
EXACT (rational). Exit status 0 iff all pass.

  H1  60-digit rebuild of a float U (scalar phase + Cayley): unitarity defect, and
      d = det(D_a + U D_b U*) agrees with sum_s mu_s z_s to 50 digits
  H2  float Gamma(theta) vs 60-digit Gamma(theta) at the rebuilt U
  H3  Lemma M: min over theta of Gamma is attained at a hull-edge normal (float, 20,000-angle grid;
      and at 60 digits on 2,000 angles); QR sampling with or without the phase fix gives the same mu
  H4  an exact Gaussian-rational configuration: exact Gamma = 60-digit Gamma to 55 digits
  H5  a 1e-9 perturbation of a contact permutation matrix: float Gamma is rounding noise, the
      60-digit value is the true O(eps^2) value (why float negatives below ~1e-12 are not evidence)
  H6  fake control: a point outside the hull gives min Gamma < 0 at 60 digits
"""
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.linalg import expm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_lib import (Q, d_exact, gamma_min_edges, gamma_theta, haar_qr, hull_ccw, lam_exact,  # noqa: E402
                      lam_np, perms, random_cayley_exact, sgn, z_exact, z_np, gap_exact)

RESULTS = []


def report(ok, label, text):
    RESULTS.append(bool(ok))
    print(("PASS" if ok else "FAIL") + f" [{label}] " + text, flush=True)


n = 5
P = perms(n)
PA = np.array(P)
SG = np.array([sgn(s) for s in P], float)
DPS = 60
mp.mp.dps = DPS


def mpc(x):
    x = complex(x)
    return mp.mpc(x.real, x.imag)


def rebuild_hp(U):
    """Exactly unitary (to 60 digits) U_hp close to w U, |w| = 1: K = Cayley parameter of w U,
    made exactly skew-Hermitian, U_hp = (I + K)^{-1}(I - K). d and mu do not see w."""
    ev = np.linalg.eigvals(U)
    grid = np.exp(2j * np.pi * np.arange(64) / 64)
    w = max(grid, key=lambda p: np.min(np.abs(p * ev + 1)))
    W = w * U
    I = np.eye(n)
    Kf = np.linalg.solve(I + W, I - W)
    K = mp.matrix(n, n)
    for i in range(n):
        for j in range(n):
            K[i, j] = mpc(Kf[i, j])
    K = (K - K.H) / 2
    Im = mp.eye(n)
    Uh = (Im + K) ** -1 * (Im - K)
    return Uh, w


def z_hp(a, b):
    out = []
    for s in P:
        v = mp.mpc(1)
        for i in range(n):
            v *= a[i] + b[s[i]]
        out.append(v)
    return out


def lam_hp(Uh):
    cd = mp.conj(mp.det(Uh))
    out = []
    for s in P:
        v = mp.mpc(sgn(s))
        for i in range(n):
            v *= Uh[i, s[i]]
        out.append(v * cd)
    return out


def d_hp(a, b, Uh):
    M = mp.diag(a) + Uh * mp.diag(b) * Uh.H
    return mp.det(M)


def gamma_hp(z, d, theta):
    r = [mp.re(theta * w) for w in z]
    m = min(r)
    S = mp.fsum(x - m for x in r)
    N = mp.re(theta * d) - m
    return N / S


def gamma_min_edges_hp(z, d):
    pts = [(mp.re(w), mp.im(w)) for w in z]
    H = hull_ccw(pts)
    best = None
    for k in range(len(H)):
        u, v = H[k], H[(k + 1) % len(H)]
        theta = mp.mpc(0, -1) * mp.conj(mp.mpc(v[0] - u[0], v[1] - u[1]))
        g = gamma_hp(z, d, theta)
        if best is None or g < best:
            best = g
    return best, len(H)


t0 = time.time()
rng = np.random.default_rng([20261216, 60])

# ------------------------------------------------------------------ H1, H2, H3
print("== H1-H3 Haar unitaries (QR) and Gaussian spectra ==")
worst_rel = worst_def = worst_g = 0.0
grid_ok = hp_grid_ok = True
qr_ok = True
for trial in range(6):
    U = haar_qr(n, rng)
    a = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    b = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    # QR without the phase fix: same mu (right diagonal phases do not change mu)
    rng2 = np.random.default_rng([20261216, 61, trial])
    Q1 = haar_qr(n, rng2, phase_fix=True)
    rng2 = np.random.default_rng([20261216, 61, trial])
    Q0 = haar_qr(n, rng2, phase_fix=False)
    qr_ok = qr_ok and np.max(np.abs(np.real(lam_np(Q1, PA, SG)) - np.real(lam_np(Q0, PA, SG)))) < 1e-13
    Uh, w = rebuild_hp(U)
    udef = mp.mnorm(Uh * Uh.H - mp.eye(n), 1)
    ah = [mpc(x) for x in a]
    bh = [mpc(x) for x in b]
    zh = z_hp(ah, bh)
    lh = lam_hp(Uh)
    dh = d_hp(ah, bh, Uh)
    sh = mp.fsum(mp.re(l) * zz for l, zz in zip(lh, zh))
    rel = abs(dh - sh) / max(abs(dh), max(abs(x) for x in zh))
    worst_rel = max(worst_rel, float(rel))
    worst_def = max(worst_def, float(udef))
    # float vs 60 digits at the float optimum direction
    z = z_np(a, b, PA)
    d = np.linalg.det(np.diag(a) + U @ np.diag(b) @ U.conj().T)
    gmin, theta, edge = gamma_min_edges(z, d)
    gh = gamma_hp(zh, dh, mpc(theta))
    worst_g = max(worst_g, abs(float(gh) - gmin))
    # Lemma M: dense grid never beats the edge minimum
    phis = np.linspace(0, 2 * np.pi, 20000, endpoint=False)
    gg = np.array([gamma_theta(z, d, np.exp(1j * f))[0] for f in phis])
    grid_ok = grid_ok and gg.min() >= gmin - 1e-12 and gg.min() - gmin < 1e-3
    ghmin, nv = gamma_min_edges_hp(zh, dh)
    ghgrid = min(gamma_hp(zh, dh, mp.expjpi(2 * k / mp.mpf(2000))) for k in range(2000))
    hp_grid_ok = hp_grid_ok and ghgrid >= ghmin - mp.mpf(10) ** -50
    print(f"   trial {trial}: hull vertices {nv}, min_theta Gamma float {gmin:.15g}, 60-digit {mp.nstr(ghmin, 20)}, "
          f"grid(float) {gg.min():.15g}")
report(worst_def < 1e-55, "HP60", f"rebuilt U is unitary to 60 digits (max defect {worst_def:.2e})")
report(worst_rel < 1e-50, "HP60", f"det(D_a + U D_b U*) = sum_s mu_s z_s to {worst_rel:.2e} relative (6 trials)")
report(worst_g < 1e-12, "HP60", f"float Gamma at the edge direction agrees with the 60-digit value "
                               f"(max difference {worst_g:.2e}; U moves by ~1e-16 in the rebuild)")
report(grid_ok, "NUMERIC", "Lemma M: on 20,000 directions, min Gamma is never below the hull-edge minimum (6 trials)")
report(bool(hp_grid_ok), "HP60", "Lemma M at 60 digits: 2,000 directions never beat the hull-edge minimum")
report(qr_ok, "NUMERIC", "QR sampling with and without the diagonal phase fix gives the same mu(U) (to 1e-13)")

# ------------------------------------------------------------------ H4
print("== H4 exact vs 60 digits ==")
U = random_cayley_exact(n, np.random.default_rng([20261216, 4]))
rr = np.random.default_rng([20261216, 5])
a = [Q(Fr(int(rr.integers(-9, 10)), int(rr.integers(1, 7))), Fr(int(rr.integers(-9, 10)), int(rr.integers(1, 7)))) for _ in range(n)]
b = [Q(Fr(int(rr.integers(-9, 10)), int(rr.integers(1, 7))), Fr(int(rr.integers(-9, 10)), int(rr.integers(1, 7)))) for _ in range(n)]
theta = Q(Fr(3, 7), Fr(-2, 5))
z = z_exact(a, b, P)
d = d_exact(a, b, U)
m, p, N, S, T = gap_exact(z, d, theta)
g_exact = N / S


def mpq(x):
    return mp.mpf(x.numerator) / mp.mpf(x.denominator)


def mpQ(x):
    return mp.mpc(mpq(x.re), mpq(x.im))


Uh = mp.matrix(n, n)
for i in range(n):
    for j in range(n):
        Uh[i, j] = mpQ(U[i][j])
ah, bh = [mpQ(x) for x in a], [mpQ(x) for x in b]
gh = gamma_hp(z_hp(ah, bh), d_hp(ah, bh, Uh), mpQ(theta))
diff = abs(gh - mpq(g_exact))
report(diff < mp.mpf(10) ** -55, "EXACT", f"exact Gamma = {float(g_exact):.15g} equals the 60-digit value to {mp.nstr(diff, 3)}")

# ------------------------------------------------------------------ H5
print("== H5 near a contact permutation matrix ==")
rng = np.random.default_rng([20261216, 7])
a = rng.standard_normal(n) + 1j * rng.standard_normal(n)
b = rng.standard_normal(n) + 1j * rng.standard_normal(n)
z = z_np(a, b, PA)
pts = [(float(w.real), float(w.imag)) for w in z]
H = hull_ccw(pts)
u, v = H[0], H[1]
theta = -1j * np.conj(complex(v[0] - u[0], v[1] - u[1]))
theta /= abs(theta)
tau = int(np.argmin(np.abs(z - complex(*u))))
Ptau = np.zeros((n, n))
Ptau[np.arange(n), P[tau]] = 1
X = rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))
Kskew = (X - X.conj().T) / 2
rows = []
neg_float = 0
for eps in (1e-9, 1e-8, 1e-7):
    vals = []
    for rep in range(5):
        Kr = Kskew * np.exp(2j * np.pi * rep / 5)
        Kr = (Kr - Kr.conj().T) / 2
        U = Ptau @ expm(eps * Kr)
        d = np.linalg.det(np.diag(a) + U @ np.diag(b) @ U.conj().T)
        gf = gamma_theta(z, d, theta)[0]
        Uh, _ = rebuild_hp(U)
        ah, bh = [mpc(x) for x in a], [mpc(x) for x in b]
        gh = gamma_hp(z_hp(ah, bh), d_hp(ah, bh, Uh), mpc(theta))
        vals.append((gf, gh))
        neg_float += gf < 0
    rows.append((eps, vals))
    print(f"   eps = {eps:g}: float Gamma " + ", ".join(f"{g:+.2e}" for g, _ in vals)
          + " | 60 digits " + ", ".join(mp.nstr(h, 3) for _, h in vals))
ok = all(h > 0 for _, vals in rows for _, h in vals) and all(
    abs(float(h)) < 1e-10 for eps, vals in rows if eps == 1e-9 for _, h in vals)
report(ok, "HP60", f"tau in T, U = P_tau expm(eps K): 60-digit Gamma > 0 and O(eps^2); "
                   f"{neg_float} of 15 float values are negative (rounding noise)")

# ------------------------------------------------------------------ H6
print("== H6 fake outside point ==")
u, v = H[2], H[3]
mid = complex((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
e = complex(v[0] - u[0], v[1] - u[1])
fake = mid - 1j * e * 1e-6               # outward (hull is to the left of e)
gf = gamma_min_edges(z, fake)[0]
gh = gamma_min_edges_hp([mpc(x) for x in z], mpc(fake))[0]
report(gf < 0 and gh < 0, "HP60", f"d moved 1e-6 |e| outside an edge: min Gamma float {gf:.3e}, 60 digits {mp.nstr(gh, 6)}")

print(f"== summary: {sum(RESULTS)} PASS, {len(RESULTS) - sum(RESULTS)} FAIL, {time.time() - t0:.1f}s ==")
sys.exit(0 if all(RESULTS) else 1)
