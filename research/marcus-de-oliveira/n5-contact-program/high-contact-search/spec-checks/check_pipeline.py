#!/usr/bin/env python3
"""SPEC.md section 5: dry run of the exact recheck pipeline on an ordinary (inside) instance.

No violation of the conjecture is known, so this checks the plumbing, not a counterexample:
  P1  exact Gaussian-rational Cayley rebuild of a float Haar unitary with a common dyadic
      denominator 2^k (k = 16 and k = 30): exact unitarity and integer sizes;
  P2  exact z, d (direct determinant and the Leibniz-weight sum), exact hull, exact
      theta_e = -i conj(e) per hull edge, exact Gamma per edge (Lemma M); agreement with float;
  P3  the optimizer-search checker check_cert.py on the same exact data, with direction
      (-Re theta, Im theta): it must refuse (d is inside) and report gap = -N exactly;
  P4  the reviewed finite verifier certificates/verify.py on the k = 16 witness: membership
      'inside', determinant equal to the exact d; the k = 30 witness exceeds its 64-digit limit;
  P5  a tampered unitary is refused by check_cert.py.
Run: nice -n 10 python3 -I -B check_pipeline.py   (from this directory or any other)
"""
import json
import subprocess
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec_lib as L  # noqa: E402

MDO = HERE.parents[2]                     # research/marcus-de-oliveira
CHECK_CERT = MDO / "optimizer-search" / "lib" / "check_cert.py"
VERIFY = MDO / "certificates" / "verify.py"
OUT = HERE / "pipeline"
OUT.mkdir(exist_ok=True)

n = 5
P = L.perms(n)
results = []


def report(ok, label, text):
    results.append(ok)
    print(("PASS" if ok else "FAIL") + " [" + label + "] " + text, flush=True)


def write_atomic(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1) + "\n")
    tmp.replace(path)


def frs(x):
    return str(x)


def cpair(w):
    return [frs(w.re), frs(w.im)]


def exact_rebuild(U, k):
    """w U ~ (I+K)^{-1}(I-K); X = Re K + Im K rounded to a common denominator 2^k;
    returns the exactly unitary Cayley matrix of K_X = (X - X^T)/2 + i (X + X^T)/2."""
    ev = np.linalg.eigvals(U)
    grid = np.exp(2j * np.pi * np.arange(64) / 64)
    w = max(grid, key=lambda p: np.min(np.abs(p * ev + 1)))
    W = w * U
    I = np.eye(n)
    K = np.linalg.solve(I + W, I - W)
    K = (K - K.conj().T) / 2
    Xf = K.real + K.imag
    D = 2 ** k
    X = [[Fr(int(round(Xf[i, j] * D)), D) for j in range(n)] for i in range(n)]
    return L.cayley_exact(L.skew_from_rationals(X)), w


def max_digits(vals):
    return max(max(len(str(abs(f.numerator))), len(str(f.denominator))) for f in vals)


def exact_gamma_edges(z, d):
    pts = [(w.re, w.im) for w in z]
    H = L.hull_ccw(pts)                    # exact: Fractions, tol 0
    best = None
    for k in range(len(H)):
        u, v = H[k], H[(k + 1) % len(H)]
        e = L.Q(v[0] - u[0], v[1] - u[1])
        theta = L.Q(0, -1) * e.conj()      # theta_e = -i conj(e)
        m, p, N, S, T = L.gap_exact(z, d, theta)
        g = N / S
        if best is None or g < best[0]:
            best = (g, theta, N, S, T)
    return best, len(H)


def run(script, arg):
    r = subprocess.run([sys.executable, "-I", "-B", str(script), str(arg)],
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout, r.stderr


t0 = time.time()
rng = np.random.default_rng(20261216)
Uf = L.haar_qr(n, rng)
af = rng.normal(size=n) + 1j * rng.normal(size=n)
bf = rng.normal(size=n) + 1j * rng.normal(size=n)
PA = np.array(P)
zf = L.z_np(af, bf, PA)
df = L.d_np(af, bf, Uf)
gf, thf, _ = L.gamma_min_edges(zf, df)
print("float: min_theta Gamma = %.12g" % gf)

DS = 2 ** 12
a = [L.Q(Fr(int(round(x.real * DS)), DS), Fr(int(round(x.imag * DS)), DS)) for x in af]
b = [L.Q(Fr(int(round(x.real * DS)), DS), Fr(int(round(x.imag * DS)), DS)) for x in bf]
z = L.z_exact(a, b, P)
ar = np.array([complex(x) for x in a]); br = np.array([complex(x) for x in b])
gr = L.gamma_min_edges(L.z_np(ar, br, PA), L.d_np(ar, br, Uf))[0]
print("float at the dyadic spectra (2^-12): min_theta Gamma = %.12g" % gr)

print("== P1/P2 exact rebuild ==")
built = {}
for k in (16, 30):
    U, w = exact_rebuild(Uf, k)
    uni = L.is_unitary_exact(U)
    dig = max_digits([f for r in U for x in r for f in (x.re, x.im)])
    d = L.d_exact(a, b, U)
    lam = L.lam_exact(U, P)
    dsum = L.ZERO
    for s in range(len(P)):
        dsum = dsum + L.Q(lam[s].re) * z[s]
    (g, theta, N, S, T), hsize = exact_gamma_edges(z, d)
    built[k] = (U, d, g, theta, N, S, dig)
    report(uni, "EXACT", "k = %d: Cayley rebuild exactly unitary over Q(i); largest integer in U has %d digits" % (k, dig))
    report(d == dsum, "EXACT", "k = %d: det(D_a + U D_b U*) = sum_s mu_s z_s exactly" % k)
    report(abs(float(g) - gr) < (1e-4 if k == 16 else 1e-8),
           "EXACT", "k = %d: exact min over %d hull edges of Gamma = %.12g (float at the same spectra %.12g, diff %.2e), |T| = %d"
           % (k, hsize, float(g), gr, abs(float(g) - gr), len(T)))

print("== P3 check_cert.py (optimizer-search) ==")
U, d, g, theta, N, S, dig = built[16]
cert = {"n": n, "a": [cpair(x) for x in a], "b": [cpair(x) for x in b],
        "U": [[cpair(x) for x in r] for r in U],
        "direction": [frs(-theta.re), frs(theta.im)],
        "note": "pipeline dry run on an inside instance; direction = (-Re theta, Im theta)"}
cpath = OUT / "cert_k16.json"
write_atomic(cpath, cert)
rc, so, se = run(CHECK_CERT, cpath)
expect = "no strict separation: gap = %s" % (-N)
report(rc == 1 and expect in so, "EXACT",
       "check_cert.py refuses the inside instance (exit %d) and reports gap = -N exactly: %s"
       % (rc, so.strip()[:90]))

bad = json.loads(json.dumps(cert))
bad["U"][0][0][0] = frs(Fr(bad["U"][0][0][0]) + Fr(1, 2 ** 40))
bpath = OUT / "cert_k16_tampered.json"
write_atomic(bpath, bad)
rc, so, se = run(CHECK_CERT, bpath)
report(rc == 1 and "not unitary" in so, "EXACT", "P5: tampered U refused by check_cert.py: " + so.strip())

print("== P4 certificates/verify.py (reviewed finite verifier) ==")
for k in (16, 30):
    U, d, g, theta, N, S, dig = built[k]
    wit = {"schemaVersion": 1, "name": "high-contact-search pipeline dry run k=%d" % k,
           "notes": "inside instance; checks plumbing only",
           "a": [cpair(x) for x in a], "b": [cpair(x) for x in b],
           "U": [[cpair(x) for x in r] for r in U]}
    wpath = OUT / ("witness_k%d.json" % k)
    write_atomic(wpath, wit)
    rc, so, se = run(VERIFY, wpath)
    if k == 16:
        ok = rc == 0
        if ok:
            res = json.loads(so)
            det_v = L.Q(Fr(res["determinant"][0]), Fr(res["determinant"][1]))
            inside = res["membership"] == "inside"
            ok = det_v == d and inside == (g >= 0)
            text = "membership %s, determinant equals exact d: %s, exact min Gamma >= 0: %s" % (
                res["membership"], det_v == d, g >= 0)
        else:
            text = "exit %d %s" % (rc, se.strip()[:200])
        report(ok, "EXACT", "k = 16 witness (%d-digit integers): " % dig + text)
    else:
        report(rc == 2 and "64 digits" in se, "EXACT",
               "k = 30 witness (%d-digit integers) is outside verify.py's 64-digit input limit (exit %d); use check_cert.py or the spec_lib exact test at that resolution" % (dig, rc))

print("== summary: %d PASS, %d FAIL, %.1fs ==" % (sum(results), len(results) - sum(results), time.time() - t0))
sys.exit(0 if all(results) else 1)
