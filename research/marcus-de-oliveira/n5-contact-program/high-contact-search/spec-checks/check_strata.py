#!/usr/bin/env python3
"""Sanity checks of the strata part of SPEC.md (n = 5).

Run:  nice -n 10 python3 -I -B check_strata.py      (about 2-4 minutes, one process)
Labels: EXACT (integer/rational arithmetic), NUMERIC (binary64, HiGHS LPs, local optimization).
Exit status 0 iff all pass. Writes facet_witnesses.json next to this file.

  S1  the 16 known non-minor facet orbits of Q5, rebuilt from the integer forms of
      pmsh-5/facets/facet_forms.json: gap >= 0, zero-set sizes, orbit sizes under the group of
      order 28,800, same orbits as facets_n5.json (A-G) and decompose.json (N1-N9), facet
      certificate (affine rank 40); dim L = 42; the 200 hexagon relations vanish on L
  S2  failing facets: minimize <mu(U), f>/<1, f> over U(5) per orbit; exact Gaussian-rational
      Cayley witness with an exactly computed negative value
  S3  LP filters: rho(U) = min{<mu(U), p> : p in L, p >= 0, sum p = 1} (< 0 iff m(U) not in Q5) on
      Haar U; Gamma >= rho_T(U) at random configurations
  S4  random 8-sets: containment in facets of each orbit; LP face closure cl(T); affine independence;
      the hexagon forcing
  S5  8-contact points: Gauss-Newton onto 8 equal real parts in homogeneous coordinates, for the
      8 smallest products and for an affinely independent 8-set; stratum dimension and first-order
      rigidity, compared with |T(x)| and with the homogenized rank of the contact vertices
"""
import json
import math
import re
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
from flint import fmpz_mat
from scipy.optimize import linprog, minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from spec_lib import (Q, cayley_exact, gamma_min_edges, gamma_theta, group_maps, haar_qr,  # noqa: E402
                      is_unitary_exact, lam_exact, lam_np, perms, sgn, skew_from_rationals, z_np)

MDO = HERE.parents[2]          # research/marcus-de-oliveira
RESULTS = []


def report(ok, label, text):
    RESULTS.append(bool(ok))
    print(("PASS" if ok else "FAIL") + f" [{label}] " + text, flush=True)


n = 5
P = perms(n)
PA = np.array(P)
SG = np.array([sgn(s) for s in P], float)
t0 = time.time()
GM, _ = group_maps(n)
print(f"   group maps built ({len(GM)} elements, {time.time() - t0:.1f}s)")

# ------------------------------------------------------------------ L and the minor coordinates
pairs = []
for k in (1, 2):
    for K in combinations(range(n), k):
        for J in combinations(range(n), k):
            pairs.append((K, J))
V = np.array([[1 if tuple(sorted(s[i] for i in K)) == J else 0 for (K, J) in pairs] for s in P], dtype=np.int64)
Vh = np.hstack([V, np.ones((120, 1), dtype=np.int64)])          # columns span L (120 x 126)
rankL = fmpz_mat(Vh.tolist()).rank()
Uu, sv, _ = np.linalg.svd(Vh.astype(float), full_matrices=False)
B = Uu[:, :rankL]                                                 # orthonormal basis of L
COORD = {(K, J): c for c, (K, J) in enumerate(pairs)}

# ------------------------------------------------------------------ S1
print("== S1 facet orbits of Q5 ==")
forms = json.loads((MDO / "pmsh-5/facets/facet_forms.json").read_text())
tok = re.compile(r"(?:(\d+)/(\d+)\*)?x(\d+)>(\d+)")


def side_vec(text):
    out = np.zeros(120, dtype=object)
    for num, den, Ks, Js in tok.findall(text):
        c = Fr(int(num), int(den)) if num else Fr(1)
        K, J = tuple(int(ch) for ch in Ks), tuple(int(ch) for ch in Js)
        col = np.array([1 if tuple(sorted(s[i] for i in K)) == tuple(sorted(J)) else 0 for s in P])
        out = out + c * col
    return out


TABLE = {"A": (84, 900), "B": (74, 14400), "C": (43, 2880), "D": (74, 14400), "E": (76, 3600),
         "F": (59, 7200), "G": (74, 14400), "N1": (54, 28800), "N2": (58, 14400), "N3": (59, 28800),
         "N4": (64, 7200), "N5": (66, 14400), "N6": (66, 28800), "N7": (68, 3600), "N8": (72, 3600),
         "N9": (74, 3600)}


def orbit_sets(Z):
    """All images of the 120-bit set Z under the group, as a unique packed uint8 array."""
    idx = np.nonzero(Z)[0]
    M = np.zeros((len(GM), 120), dtype=bool)
    rows = np.repeat(np.arange(len(GM)), len(idx))
    M[rows, GM[:, idx].ravel()] = True
    pk = np.packbits(M, axis=1)
    return np.unique(pk, axis=0)


ref = {}
f5 = json.loads((MDO / "n5-contact-program/strata/facets_n5.json").read_text())
nonminor = [o for o in f5["orbits"] if not o["minor"]]
for lab, o in zip("ABCDEFG", nonminor):     # facets_n5.json lists the non-minor orbits in table order
    ref[lab] = o["zero_set"]
for o in json.loads((MDO / "pmsh-5/facets/decompose.json").read_text())["new_orbits"]:
    ref[o["label"]] = o["zero_set"]

GAP, ZS, ORB = {}, {}, {}
ok_nonneg = ok_size = ok_orbit = ok_ref = ok_cert = True
for lab, form in forms.items():
    lhs, rhs = form.split("<=")
    f = side_vec(rhs) - side_vec(lhs)
    fq = [Fr(x) for x in f]
    ok_nonneg &= min(fq) == 0
    Z = np.array([x == 0 for x in fq])
    ok_size &= int(Z.sum()) == TABLE[lab][0]
    orb = orbit_sets(Z)
    ok_orbit &= len(orb) == TABLE[lab][1]
    Zr = np.zeros(120, dtype=bool)
    Zr[ref[lab]] = True
    same = (np.packbits(Zr)[None, :] == orb).all(axis=1).any()
    ok_ref &= bool(same)
    ok_cert &= fmpz_mat(Vh[Z].tolist()).rank() == 41
    den = math.lcm(*[x.denominator for x in fq])
    GAP[lab] = np.array([int(x * den) for x in fq], dtype=np.int64)
    ZS[lab] = Z
    ORB[lab] = orb
report(rankL == 42, "EXACT", f"dim L = rank of the 126 squared-minor/constant vectors = {rankL} (expected 42)")
report(ok_nonneg, "EXACT", "16 facet forms: gap f = rhs - lhs >= 0 on all 120 permutations, min 0")
report(ok_size, "EXACT", "zero-set sizes 84,74,43,74,76,59,74 (A-G) and 54,58,59,64,66,66,68,72,74 (N1-N9)")
report(ok_orbit, "EXACT", "orbit sizes under the group of order 28,800 match the tables "
                          f"(total {sum(len(o) for o in ORB.values())} non-minor facets)")
report(ok_ref, "EXACT", "each rebuilt facet lies in the orbit of the stored zero set (facets_n5.json, decompose.json)")
report(ok_cert, "EXACT", "facet certificate: the zero set of each form has affine rank 40 (homogenized rank 41)")
hex_ok = True
nhex = 0
for K in combinations(range(n), 3):
    for J in combinations(range(n), 3):
        Kc = [i for i in range(n) if i not in K]
        Jc = [j for j in range(n) if j not in J]
        for rho in permutations(Jc):
            h = np.zeros(120, dtype=np.int64)
            for tau in permutations(J):
                s = [0] * n
                for i, j in zip(K, tau):
                    s[i] = j
                for i, j in zip(Kc, rho):
                    s[i] = j
                h[P.index(tuple(s))] += sgn(tuple(s))
            hex_ok &= not np.any(h @ Vh)
            nhex += 1
from flint import fmpq_mat  # noqa: E402
rr = np.random.default_rng([20261216, 1])
ok = True
for trial in range(3):
    a = [complex(int(rr.integers(-5, 6)), int(rr.integers(-5, 6))) for _ in range(5)]
    b = [complex(int(rr.integers(-5, 6)), int(rr.integers(-5, 6))) for _ in range(5)]
    zz = [np.prod([a[i] + b[s[i]] for i in range(5)]) for s in P]
    for part in ([int(round(w.real)) for w in zz], [int(round(w.imag)) for w in zz]):
        M = fmpz_mat([list(map(int, Vh[k])) + [part[k]] for k in range(120)])
        ok &= M.rank() == 42
report(ok, "EXACT", "z(a,b) lies in L tensor C: appending Re z or Im z to the 126 spanning vectors keeps rank 42 "
                    "(3 Gaussian-integer spectra), so X lies in L_C")
report(hex_ok, "EXACT", f"all {nhex} hexagon alternating sums vanish on L, so the hexagon filter is implied by p in L, p >= 0")

# ------------------------------------------------------------------ S2
print("== S2 failing facets: minimum over U(5) and exact witnesses ==")


def mu_np(U):
    return np.real(lam_np(U, PA, SG))


def cay(X):
    K = 0.5 * (X - X.T) + 0.5j * (X + X.T)
    I = np.eye(n)
    return np.linalg.solve(I + K, I - K)


def minimize_facet(fn, rng, starts=4):
    best = None
    for st in range(starts):
        U0 = haar_qr(n, rng)
        for stage in range(2):
            res = minimize(lambda x: fn(U0 @ cay(x.reshape(n, n))), np.zeros(n * n), method="L-BFGS-B",
                           options={"maxiter": 300})
            U0 = U0 @ cay(res.x.reshape(n, n))
        val = fn(U0)
        if best is None or val < best[0]:
            best = (val, U0)
    return best


def exact_witness(U, den=10 ** 8):
    """Gaussian-rational unitary near w U (scalar phase w): rational Cayley parameter, exact Cayley."""
    ev = np.linalg.eigvals(U)
    grid = np.exp(2j * np.pi * np.arange(64) / 64)
    w = max(grid, key=lambda p: np.min(np.abs(p * ev + 1)))
    W = w * U
    I = np.eye(n)
    Kf = np.linalg.solve(I + W, I - W)
    Xf = Kf.real + Kf.imag                       # skew_from_real inverse
    X = [[Fr(float(Xf[i, j])).limit_denominator(den) for j in range(n)] for i in range(n)]
    return X, cayley_exact(skew_from_rationals(X))


rng = np.random.default_rng([20261216, 2])
wit = {}
ok_fail = ok_valid = True
for lab in forms:
    f = GAP[lab].astype(float)
    fn = (lambda f: (lambda U: float(mu_np(U) @ f) / f.sum()))(f)
    val, U = minimize_facet(fn, rng)
    X, Ue = exact_witness(U)
    lam = lam_exact(Ue, P)
    ex = sum(lam[k].re * int(GAP[lab][k]) for k in range(120)) / int(GAP[lab].sum())
    uni = is_unitary_exact(Ue)
    raw = val * GAP[lab].sum() / 1.0
    print(f"   {lab:3s}: min over U(5) of <mu,f>/<1,f> = {val:+.6e}  (integer form: {raw:+.5f}); "
          f"exact value at the rational witness {float(ex):+.6e}")
    if lab in ("A", "N8"):
        ok_valid &= val > -1e-9
    else:
        ok_fail &= uni and ex < 0
    wit[lab] = {"form": forms[lab], "min_float_normalized": val, "min_float_integer_form": raw,
                "exact_value_normalized": [str(ex.numerator), str(ex.denominator)],
                "exact_value_float": float(ex), "exactly_unitary": uni,
                "cayley_X": [[str(x) for x in row] for row in X],
                "note": "U = (I+K)^{-1}(I-K), K = (X - X^T)/2 + i (X + X^T)/2, exactly unitary over Q(i)"}
report(ok_fail, "EXACT", "14 orbits (B-G, N1-N7, N9) fail on U(5): each has an exactly unitary Gaussian-rational U "
                         "with an exactly computed negative value")
report(ok_valid, "NUMERIC", "orbits A (proved valid, physical-a) and N8: no negative value found (> -1e-9)")
(HERE / "facet_witnesses.json").write_text(json.dumps(wit, indent=1))

# ------------------------------------------------------------------ S3
print("== S3 LP filters rho(U), rho_T(U) ==")


def rho(mu, T=()):
    c = B.T @ mu
    A_ub = -B
    b_ub = np.zeros(120)
    A_eq = [B.sum(axis=0)] + [B[t] for t in T]
    b_eq = [1.0] + [0.0] * len(T)
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=np.array(A_eq), b_eq=np.array(b_eq), bounds=[(None, None)] * B.shape[1],
                method="highs")
    assert r.status == 0, r.message
    return r.fun


rng = np.random.default_rng([20261216, 3])
vals = np.array([rho(mu_np(haar_qr(n, rng))) for _ in range(400)])
frac = float(np.mean(vals < -1e-9))
print(f"   400 Haar U: rho < -1e-9 for {np.sum(vals < -1e-9)} ({100 * frac:.1f}%); min rho {vals.min():.3e}; "
      f"median {np.median(vals):.3e}")
Ostar = np.array([[1, 4, 4, 4], [-4, 1, 4, -4], [-4, -4, 1, 4], [-4, 4, -4, 1]]) / 7.0
Uo = np.eye(n)
Uo[:4, :4] = Ostar
ro = rho(mu_np(Uo))
report(ro < -1e-9, "NUMERIC", f"rho(O* + 1) = {ro:.6e} < 0 (Drury: m(O*) is outside Q4, so m(O* + 1) is outside Q5)")
report(0 < frac < 1, "NUMERIC", f"a fraction {frac:.3f} of Haar U(5) has m(U) outside Q5; for the others "
                                "d_U(a,b) is in the hull for all spectra (Lemma 1 + Q5), so they need no spectral search")
ok = True
worst = np.inf
for trial in range(60):
    U = haar_qr(n, rng) if trial % 2 else Uo @ cay(0.3 * rng.standard_normal((n, n)))
    a = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    b = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    z = z_np(a, b, PA)
    d = np.linalg.det(np.diag(a) + U @ np.diag(b) @ U.conj().T)
    g, theta, _ = gamma_min_edges(z, d)
    _, _, _, T = gamma_theta(z, d, theta)
    rt = rho(mu_np(U), T)
    ok &= g >= rt - 1e-9
    worst = min(worst, g - rt)
report(ok, "NUMERIC", f"Gamma >= rho_T(x)(U) at 60 random configurations (min difference {worst:.3e})")

# ------------------------------------------------------------------ S4
print("== S4 random 8-sets ==")
rng = np.random.default_rng([20261216, 4])
NT = 20000
Ts = np.array([np.sort(rng.choice(120, 8, replace=False)) for _ in range(NT)])
failing = [lab for lab in forms if lab not in ("A", "N8")]
contained = {}
for lab, orb in ORB.items():
    bits = np.unpackbits(orb, axis=1)[:, :120].astype(bool)     # facets x 120
    inc = np.packbits(bits.T, axis=1)                            # 120 x facets/8
    hit = np.zeros(NT, dtype=bool)
    for c0 in range(0, NT, 500):
        sub = inc[Ts[c0:c0 + 500]]                               # 500 x 8 x bytes
        hit[c0:c0 + 500] = np.bitwise_and.reduce(sub, axis=1).any(axis=1)
    contained[lab] = hit
any_fail = np.any([contained[l] for l in failing], axis=0)
for lab in forms:
    print(f"   {lab:3s}: {100 * contained[lab].mean():6.2f}% of {NT} random 8-sets lie on a facet of this orbit")
print(f"   any failing orbit: {100 * any_fail.mean():.2f}%; only A/N8 among known: "
      f"{100 * np.mean(~any_fail & (contained['A'] | contained['N8'])):.2f}%; on no known non-minor facet: "
      f"{100 * np.mean(~any_fail & ~contained['A'] & ~contained['N8']):.2f}%")
report(contained["A"].all(), "EXACT", f"all {NT} random 8-sets lie on an orbit-A facet (strata README: all 200,000)")


def closure(T):
    out = [k for k in range(120) if k not in T]
    m = len(out)
    nb = B.shape[1]
    c = np.concatenate([np.zeros(nb), -np.ones(m)])
    A1 = np.hstack([-B, np.zeros((120, m))])                      # p >= 0
    A2 = np.hstack([-B[out], np.eye(m)])                          # s <= p
    A_ub = np.vstack([A1, A2])
    b_ub = np.zeros(120 + m)
    A_eq = np.hstack([B[list(T)], np.zeros((len(T), m))])
    bounds = [(None, None)] * nb + [(0, 1)] * m
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=np.zeros(len(T)), bounds=bounds, method="highs")
    assert r.status == 0, r.message
    s = r.x[nb:]
    return sorted(set(T) | {out[i] for i in range(m) if s[i] < 0.5})


def rank_h(T):
    """Homogenized rank of the contact vertices: rank of {(v_s, 1) : s in T} (exact)."""
    return fmpz_mat(Vh[list(T)].tolist()).rank()


def aff_closure(T):
    """{s : v_s in aff{v_t : t in T}} (exact)."""
    r = rank_h(T)
    return [k for k in range(120) if k in T or fmpz_mat(Vh[list(T) + [k]].tolist()).rank() == r]


sizes, affind = [], []
for T in Ts[:300]:
    sizes.append(len(closure(list(T))))
sizes = np.array(sizes)
for T in Ts[:3000]:
    affind.append(rank_h(T) == 8)
uniq, cnt = np.unique(sizes, return_counts=True)
print("   LP face closure |cl(T)| over 300 random 8-sets: " + ", ".join(f"{u}: {c}" for u, c in zip(uniq, cnt)))
print(f"   affinely independent (homogenized rank 8) among 3,000 random 8-sets: {100 * np.mean(affind):.2f}%")
census = json.loads((MDO / "n5-contact-program/strata/census_n5.json").read_text())
cs = [(len(closure(e["T"])), rank_h(e["T"])) for e in census["settled_not_automatic"]]
print(f"   census 8-sets (strata/census_n5.json, {len(cs)} sets): (|cl(T)|, rank_h(T)) = {cs}")
report(len(sizes) == 300, "NUMERIC", f"face closure computed for 300 random 8-sets: {np.mean(sizes == 8) * 100:.1f}% are face-closed")
face0 = [k for k, s in enumerate(P) if s[0] == 0]
ok = True
for rep in range(10):
    T = list(rng.choice(face0, 8, replace=False))
    ok &= set(closure(T)) <= set(face0)
report(ok, "NUMERIC", "10 random 8-subsets of the face {s(0) = 0}: the LP closure stays inside that 24-vertex face")
ok = True
for rep in range(10):
    K = tuple(sorted(rng.choice(5, 3, replace=False)))
    J = tuple(sorted(rng.choice(5, 3, replace=False)))
    Kc = [i for i in range(5) if i not in K]
    Jc = [j for j in range(5) if j not in J]
    hexa = []
    for tau in permutations(J):
        s = [0] * 5
        for i, j in zip(K, tau):
            s[i] = j
        for i, j in zip(Kc, Jc):
            s[i] = j
        hexa.append(P.index(tuple(s)))
    others = [k for k in range(120) if k not in hexa]
    T = hexa[:5] + list(rng.choice(others, 3, replace=False))
    ok &= hexa[5] in closure(T) and hexa[5] in aff_closure(T) and rank_h(hexa) == 5
report(ok, "EXACT/NUMERIC", "5 vertices of a hexagon force the 6th: it lies in the affine closure (exact) and the LP closure; "
                            "a hexagon has homogenized rank 5")

# ------------------------------------------------------------------ S5
print("== S5 8-contact points in homogeneous coordinates: count by rank, not by permutations ==")
ROWS = np.arange(120)


def F_and_J(y):
    """F_s = prod_i [v_i, w_s(i)] and its complex Jacobian in the 20 coordinates of (v, w)."""
    c = y[:20] + 1j * y[20:]
    v, w = c[:10].reshape(5, 2), c[10:].reshape(5, 2)
    Bm = v[:, 0, None] * w[None, :, 1] - v[:, 1, None] * w[None, :, 0]
    fac = Bm[np.arange(5)[None, :], PA]
    pre = np.ones((120, 6), complex)
    suf = np.ones((120, 6), complex)
    for i in range(5):
        pre[:, i + 1] = pre[:, i] * fac[:, i]
    for i in range(4, -1, -1):
        suf[:, i] = suf[:, i + 1] * fac[:, i]
    other = pre[:, :5] * suf[:, 1:]
    J = np.zeros((120, 20), complex)
    for i in range(5):
        j, o = PA[:, i], other[:, i]
        J[ROWS, 2 * i] += o * w[j, 1]
        J[ROWS, 2 * i + 1] += -o * w[j, 0]
        J[ROWS, 10 + 2 * j] += -o * v[i, 1]
        J[ROWS, 10 + 2 * j + 1] += o * v[i, 0]
    return pre[:, 5], J, v, w


def realify(J):
    return np.hstack([J, 1j * J])          # derivatives in (Re y, Im y) of a holomorphic map


def chordal(v, w):
    """min chordal separation of the 10 points a_i = v_i, -b_j = w_j on P^1: collisions and zero factors."""
    nv, nw = np.linalg.norm(v, axis=1), np.linalg.norm(w, axis=1)
    br = lambda x, y: abs(x[0] * y[1] - x[1] * y[0])
    ca = min(br(v[i], v[k]) / (nv[i] * nv[k]) for i in range(5) for k in range(i + 1, 5))
    cb = min(br(w[i], w[k]) / (nw[i] * nw[k]) for i in range(5) for k in range(i + 1, 5))
    cz = min(br(v[i], w[j]) / (nv[i] * nw[j]) for i in range(5) for j in range(5))
    return ca, cb, cz


def impose(y, T):
    pi = T[0]
    for it in range(80):
        F, J, _, _ = F_and_J(y)
        h = F.real[T[1:]] - F.real[pi]
        if np.max(np.abs(h)) < 1e-13 * np.max(np.abs(F)):
            return y, True
        Jh = (realify(J)[T[1:]] - realify(J)[pi]).real
        y = y - np.linalg.lstsq(Jh, h, rcond=None)[0]
    return y, False


def analyse(y, T):
    F, J, v, w = F_and_J(y)
    pi = T[0]
    gaps = F.real - F.real[pi]
    scale = np.max(np.abs(F))
    Tx = list(np.nonzero(np.abs(gaps) <= 1e-9 * scale)[0])
    supporting = set(T) <= set(Tx) and gaps.min() >= -1e-9 * scale
    Jr = realify(J)
    Jh = (Jr[T[1:]] - Jr[pi]).real
    Nul = np.linalg.svd(Jh)[2][np.linalg.matrix_rank(Jh):].T
    R = np.vstack([Jr.real, Jr.imag])
    svR = np.linalg.svd(R, compute_uv=False)
    svT = np.linalg.svd(R @ Nul, compute_uv=False)
    Ub = np.linalg.svd(J)[0][:, :8]                                # T_x X (complex dimension 8)
    pix = Tx[0]
    C = np.zeros((len(Tx), 120), complex)
    for r_, s in enumerate(Tx[1:]):
        C[r_, s], C[r_, pix] = 1, -1
    C[-1, :] = 1
    C[-1, pix] -= 120
    svC = np.linalg.svd(C @ Ub, compute_uv=False)
    return dict(supporting=supporting, Tx=Tx, rkR=int(np.sum(svR > 1e-9 * svR[0])),
                rkT=int(np.sum(svT > 1e-9 * svT[0])), rkC=int(np.sum(svC > 1e-8 * svC[0])),
                rh=rank_h(Tx), sep=min(chordal(v, w)))


def neighbours(s, t):
    return sum(1 for i in range(5) if s[i] != t[i]) == 2      # differ by one transposition (left or right)


rng = np.random.default_rng([20261216, 9])
small, sep = [], []
for trial in range(20):
    y0 = rng.standard_normal(40)
    F, _, _, _ = F_and_J(y0)
    order = list(np.argsort(F.real))
    y, conv = impose(y0.copy(), order[:8])                      # (i) the 8 smallest real parts
    if conv:
        small.append(analyse(y, order[:8]))
    Ti = []                                                      # (ii) affinely independent, no neighbours
    for k in order:
        if any(neighbours(P[k], P[t]) for t in Ti):
            continue
        if rank_h(Ti + [k]) == len(Ti) + 1:
            Ti.append(k)
        if len(Ti) == 8:
            break
    y, conv = impose(y0.copy(), Ti)
    if conv:
        sep.append(analyse(y, Ti))
fmt = lambda rs: [(len(r["Tx"]), r["rh"], r["rkC"], r["rkT"], f"{r['sep']:.0e}", "S" if r["supporting"] else "-") for r in rs]
print("   tuples: (|T(x)|, rank_h T(x), rank of the Lambda-conditions on T_x X, real rank of dPhi on the contact")
print("            tangent space, min chordal separation, S = every other product behind the line)")
print(f"   (i) 8 smallest, {len(small)} converged: {fmt(small)}")
print(f"   (ii) affinely independent, no transposition neighbours, {len(sep)} converged: {fmt(sep)}")
allr = small + sep
report(all(r["rkR"] == 16 for r in allr), "NUMERIC", f"rank dPhi = 16 at all {len(allr)} points (dim_C X = 8)")
report(all(r["rkC"] <= min(r["rh"], 8) for r in allr), "NUMERIC",
       "rank of the Lambda-conditions on T_x X <= min(rank_h T(x), 8) at every point (Corollary R)")
nd = [r for r in sep if r["sep"] > 1e-3 and len(r["Tx"]) == 8]
report(len(nd) >= 8 and sum(r["rkC"] == 8 and r["rkT"] == 9 for r in nd) >= 0.8 * len(nd), "NUMERIC",
       f"{sum(r['rkC'] == 8 and r['rkT'] == 9 for r in nd)} of {len(nd)} nondegenerate points with exactly 8 equal real "
       "parts are rigid to first order, with a 9-dimensional real contact tangent image (8 normalized + 1 radial)")
sup = [r for r in small if r["supporting"]]
report(all(r["sep"] < 1e-6 and r["rkC"] < 8 for r in sup), "NUMERIC",
       f"all {len(sup)} supporting points reached by projecting the 8 smallest products are degenerate (collision or "
       "zero factor, chordal separation < 1e-6) and not rigid, although |T(x)| >= 8: the sink a search must guard against")
print(f"   supporting nondegenerate 8-contact points found here: {sum(1 for r in sep if r['supporting'] and r['sep'] > 1e-3)} "
      "(realizability is left to the search)")

print(f"== summary: {sum(RESULTS)} PASS, {len(RESULTS) - sum(RESULTS)} FAIL, {time.time() - t0:.1f}s ==")
sys.exit(0 if all(RESULTS) else 1)
