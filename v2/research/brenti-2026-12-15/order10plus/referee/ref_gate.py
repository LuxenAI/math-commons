#!/usr/bin/env python3
"""Referee's own replay of the (C_ae,mu) gate certificates (GLUING-AE Lemma 3.3/3.4, Corollary 5.1).

Written from the definitions (GLUING section 1.5, GLUING-AE Lemma 3.3) and from what the certificate states
(item list, point recipe, digest line format).  The certifier's and verifier's code was not read.
Exact integer arithmetic; flint fmpz_mat.det as an exact determinant; a second Fraction-only route
(Cox-de Boor values, derivative formula, Gaussian elimination) on a sample.

H^{(mu,b)}_{n0-1}(x) = det[U1(b), U1'(b), .., U1^{(n0-2)}(b), U1(x_1), .., U1(x_N)],  U1 = (M_{b+1},..,M_{b+mu-1}).
Row i (order q=b+1+i) is scaled by (q-1)! 64^(q-1) > 0 so that every entry is an integer at points c+u/64.

Usage: python3 -I -B ref_gate.py CERTS r theta [--sample K] [--fraction-sample K2]
  --sample K: evaluate every cell of items with <= K cells, else K deterministic cells (first, last, spread);
  default: every cell of every item (full replay, digests compared).
"""
import sys, json, hashlib, time, random
from fractions import Fraction
from math import comb, factorial
import flint

FAILS = []


def check(tag, cond, msg=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + (": " + msg if msg else ""), flush=True)
    if not cond:
        FAILS.append(tag)


def cells(b, n0, N):
    """All c in Z^N with b <= c_1 <= ... <= c_N and c_r <= b+n0+r-2, in lexicographic order."""
    out = []
    cur = []

    def rec(r, lo):
        if r > N:
            out.append(tuple(cur))
            return
        for v in range(lo, b + n0 + r - 2 + 1):
            cur.append(v)
            rec(r + 1, v)
            cur.pop()
    rec(1, b)
    return out


def ballot(N, n0):
    return comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)


def primary_u(c):
    """Numerators over 64 of the primary recipe point: per group of g equal c_r, t_k = (k+1)*floor(64/(g+1))/64."""
    u = []
    r = 0
    N = len(c)
    while r < N:
        g = 1
        while r + g < N and c[r + g] == c[r]:
            g += 1
        st = 64 // (g + 1)
        u.extend((k + 1) * st for k in range(g))
        r += g
    return u


class Item:
    def __init__(self, mu, b, n0):
        self.mu, self.b, self.n0, self.N = mu, b, n0, mu - n0
        self.qs = [b + 1 + i for i in range(mu - 1)]
        # derivative columns at b, scaled rows: 64^(q-1) (q-1)!/(q-1-k)! sum_{i<b} (-1)^i C(q,i) (b-i)^(q-1-k)
        self.dcols = []
        for k in range(n0 - 1):
            col = []
            for q in self.qs:
                assert k <= q - 2
                s = sum((-1) ** i * comb(q, i) * (b - i) ** (q - 1 - k) for i in range(0, min(b, q + 1)))
                col.append(64 ** (q - 1) * (factorial(q - 1) // factorial(q - 1 - k)) * s)
            self.dcols.append(col)
        self.scale = 1
        for q in self.qs:
            self.scale *= factorial(q - 1) * 64 ** (q - 1)
        self.pc = {}

    def piece(self, q, c):
        key = (q, c)
        P = self.pc.get(key)
        if P is None:
            P = flint.fmpz_poly([0])
            for i in range(0, min(c, q) + 1):
                P += (-1) ** i * comb(q, i) * flint.fmpz_poly([64 * (c - i), 1]) ** (q - 1)
            self.pc[key] = P
        return P

    def H_scaled(self, c, u):
        """det of the scaled integer matrix at x_r = c_r + u_r/64 (requires 0 < u_r < 64)."""
        n = self.mu - 1
        rows = []
        for i, q in enumerate(self.qs):
            row = [self.dcols[k][i] for k in range(self.n0 - 1)]
            for r in range(self.N):
                row.append(int(self.piece(q, c[r])(u[r])))
            rows.append(row)
        return int(flint.fmpz_mat(rows).det())

    def H(self, c, u):
        return Fraction(self.H_scaled(c, u), self.scale)


# ---- independent Fraction route (no truncated-power pieces, no flint) ----
_cdb = {}


def M_cdb(q, x):
    key = (q, x)
    v = _cdb.get(key)
    if v is not None:
        return v
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    elif x <= 0 or x >= q:
        v = Fraction(0)
    else:
        v = (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
    _cdb[key] = v
    return v


def dM(q, k, x):
    """k-th derivative of M_q (k <= q-2): sum_nu (-1)^nu C(k,nu) M_{q-k}(x-nu)."""
    return sum((-1) ** nu * comb(k, nu) * M_cdb(q - k, x - nu) for nu in range(k + 1))


def det_frac(A):
    A = [list(r) for r in A]
    n = len(A)
    d = Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return d


def H_frac(mu, b, n0, x):
    qs = [b + 1 + i for i in range(mu - 1)]
    cols = [[dM(q, k, Fraction(b)) for q in qs] for k in range(n0 - 1)]
    cols += [[M_cdb(q, xr) for q in qs] for xr in x]
    mat = [[cols[j][i] for j in range(mu - 1)] for i in range(mu - 1)]
    return det_frac(mat)


def fmt_H(h):
    return f"{h.numerator}/{h.denominator}"


def main():
    certs, r, th = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    sample = None
    fsample = 40
    if "--sample" in sys.argv:
        sample = int(sys.argv[sys.argv.index("--sample") + 1])
    if "--fraction-sample" in sys.argv:
        fsample = int(sys.argv[sys.argv.index("--fraction-sample") + 1])
    cert = json.load(open(f"{certs}/cae_r{r}_t{th}.json"))
    want = [[mu, th + r - mu, n0] for mu in range(3, r + 1) for n0 in range(2, mu)]
    check(f"items r={r}", cert["item_list"] == want and len(cert["items"]) == len(want) == comb(r - 1, 2)
          and [[it["mu"], it["b"], it["n0"]] for it in cert["items"]] == want,
          f"item list = Corollary 5.1 chain (mu=3..{r}, b=theta+r-mu, n0=2..mu-1): {len(want)} items = C(r-1,2)")
    check(f"cert flags r={r}", cert["pass"] is True and all(it["pass"] and it["primary_zero"] == 0 and it["primary_negative"] == 0
          and not it["fallback_exceptions"] and not it["unresolved_cells"] and it["negative_count"] == 0 for it in cert["items"]),
          "pass flags, no zero/negative/fallback/unresolved recorded")
    rng = random.Random(f"referee-{r}-{th}")
    tot_cells = 0
    tot_eval = 0
    tot_pos = 0
    tot_nonpos = 0
    dig_match = 0
    dig_try = 0
    fr_checked = 0
    fr_bad = 0
    fmt_found = None
    t0 = time.time()
    for it in cert["items"]:
        mu, b, n0 = it["mu"], it["b"], it["n0"]
        N = mu - n0
        cl = cells(b, n0, N)
        nC = len(cl)
        tot_cells += nC
        okc = nC == ballot(N, n0) == it["cells"] == it["cells_formula"] and len(set(cl)) == nC
        # membership: each cell satisfies the constraints by construction; check strictly lexicographic order
        okc &= all(cl[i] < cl[i + 1] for i in range(nC - 1))
        if not okc:
            check(f"cells {it['name']}", False, f"{nC} vs cert {it['cells']}")
        I = Item(mu, b, n0)
        full = (sample is None) or nC <= sample
        if full:
            idx = range(nC)
        else:
            s = set(range(min(50, nC))) | set(range(max(0, nC - 50), nC))
            while len(s) < sample:
                s.add(rng.randrange(nC))
            idx = sorted(s)
        lines = []
        nonpos = 0
        for i in idx:
            c = cl[i]
            u = primary_u(c)
            # membership of the recipe point in C_c and in D
            x = [Fraction(c[k]) + Fraction(u[k], 64) for k in range(N)]
            assert all(0 < uk < 64 for uk in u)
            assert all(x[k] < x[k + 1] for k in range(N - 1)) and x[0] > b
            assert all(x[k] < b + n0 + (k + 1) - 1 for k in range(N))
            h = I.H(c, u)
            tot_eval += 1
            if h > 0:
                tot_pos += 1
            else:
                nonpos += 1
                tot_nonpos += 1
                print("  NONPOSITIVE", it["name"], c, u, h)
            if full:
                lines.append((c, u, h))
        if full:
            dig_try += 1
            # digest line format stated by the certificate: 'c_1,..,c_N|u_1,..,u_N|W|num/den (H reduced)'
            cands = ["64", "P", "p", "primary", "0", "1", "W"] if fmt_found is None else [fmt_found]
            got = False
            for W in cands:
                for hstyle in ("frac", "str"):
                    s = "".join(",".join(map(str, c)) + "|" + ",".join(map(str, u)) + "|" + W + "|" +
                                (fmt_H(h) if hstyle == "frac" else str(h)) + "\n" for (c, u, h) in lines)
                    if hashlib.sha256(s.encode()).hexdigest() == it["digest_primary"]:
                        got = True
                        fmt_found = W
                        break
                if got:
                    break
            dig_match += got
            if not got:
                print("  digest not reproduced for", it["name"])
        # Fraction route on a few cells
        for _ in range(min(fsample, nC) if mu <= 12 else min(max(2, fsample // 8), nC)):
            c = cl[rng.randrange(nC)]
            u = primary_u(c)
            x = [Fraction(c[k]) + Fraction(u[k], 64) for k in range(N)]
            hf = H_frac(mu, b, n0, x)
            fr_checked += 1
            if hf != I.H(c, u):
                fr_bad += 1
                print("  FRACTION ROUTE MISMATCH", it["name"], c)
        print(f"  {it['name']}: cells {nC} (ballot {ballot(N, n0)}), evaluated {len(idx)}, nonpositive {nonpos}"
              + (f", digest {'equal' if (full and got) else ('NOT equal' if full else 'n/a (sampled)')}") +
              f"  [{time.time() - t0:.0f}s]", flush=True)
    check(f"cells r={r}", tot_cells == cert["total_cells"], f"own enumeration: {tot_cells} cells (certificate {cert['total_cells']}); per item = ballot formula = certificate")
    check(f"H r={r}", tot_nonpos == 0 and tot_pos == tot_eval, f"H exact at the primary point of {tot_eval} cells: all > 0")
    if dig_try:
        check(f"digest r={r}", dig_match == dig_try, f"digest_primary reproduced for {dig_match}/{dig_try} fully evaluated items (W field = {fmt_found!r})")
    check(f"fraction route r={r}", fr_bad == 0, f"{fr_checked} cells: Cox-de Boor/derivative-formula/Fraction elimination H equals flint route")
    print(f"REF GATE r={r}: " + ("ALL PASS" if not FAILS else "FAILURES: " + ", ".join(FAILS)) + f"  ({time.time() - t0:.0f}s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
