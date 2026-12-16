"""Referee check 4: the (C_mu) hypotheses, by an own exact census (data from the definitions,
signs by hcensus.c with GMP), compared cell by cell with the certifier's census files.

Item (mu, b, n0): H = det[U_1(b), ..., U_1^{(n0-2)}(b), U_1(x_1), ..., U_1(x_N)], U_1 = (M_{b+1..b+mu-1}).
Rows scaled by (q-1)! > 0.  On piece [c,c+1], row i of U_1(c+t) = sum_j beta_j B^d_j(t), d = b+mu-2;
gamma_j = C(d,j) beta_j (positive scaling) = coefficient of s^j in (1+s)^d P(s/(1+s)).
Leaf lemma (ADDENDUM 3.4 Lemma H): all admissible leaf minors >= 0 and one > 0 => H > 0 on the cell.
Usage: own_census.py TARGET [--sample K] [--only mu,n0] [--control]
"""
import itertools, json, os, subprocess, sys, time
from math import comb, factorial
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spl import piece, peval, pderiv

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.join(HERE, "..", "..", "certs")
BIN = os.path.join(HERE, "hcensus")


def item_data(mu, b, n0):
    n, N, d = mu - 1, mu - n0, b + mu - 2
    qs = [b + 1 + i for i in range(n)]
    F = []
    for rho in range(n0 - 1):
        col = []
        for q in qs:
            right = peval(pderiv(piece(q, b), rho), 0)
            left = peval(pderiv(piece(q, b - 1), rho), 1)
            assert left == right, "derivative not two-sided"
            col.append(right)
        F.append(col)
    pieces = list(range(b, b + mu - 1))
    gam = {}
    for c in pieces:
        vecs = []
        for j in range(d + 1):
            v = []
            for q in qs:
                a = piece(q, c)
                v.append(sum(a[k] * comb(d - k, j - k) for k in range(min(j, len(a) - 1) + 1)))
            vecs.append(v)
        gam[c] = vecs
    cells = [c for c in itertools.combinations_with_replacement(range(b, b + mu - 1), N)
             if all(c[r] <= b + n0 + (r + 1) - 2 for r in range(N))]
    return n, N, d, F, pieces, gam, cells


def run_item(mu, b, n0, cell_ids=None, control=None):
    n, N, d, F, pieces, gam, cells = item_data(mu, b, n0)
    if control == "Fneg":
        F = [[-x for x in F[0]]] + F[1:]
    if control and control[0] == "gneg":
        _, cc, jj = control
        gam = dict(gam)
        gam[cc] = [([-x for x in v] if j == jj else v) for j, v in enumerate(gam[cc])]
    ids = list(range(len(cells))) if cell_ids is None else cell_ids
    lines = ["%d %d %d %d %d %d" % (n, n0 - 1, N, d, len(pieces), len(ids))]
    for col in F:
        lines.append(" ".join(map(str, col)))
    for c in pieces:
        for v in gam[c]:
            lines.append(" ".join(map(str, v)))
    for i in ids:
        lines.append(" ".join(str(c - b) for c in cells[i]))
    out = subprocess.run(["nice", "-n", "10", BIN], input="\n".join(lines) + "\n", capture_output=True,
                         text=True, check=True).stdout
    res = {}
    for ln in out.split("\n"):
        f = ln.split()
        if f and f[0] == "CELL":
            v = list(map(int, f[2:]))
            res[tuple(cells[ids[int(f[1])]])] = {"minors": v[0], "zero": v[1], "pos": v[2], "neg": v[3]}
    assert len(res) == len(ids)
    return res, cells


def load_census(target):
    m, a0 = target
    out = {}
    for route in ("F", "P"):
        fn = os.path.join(CERTS, "leafc_m%d_a%d_%s.json" % (m, a0, route))
        if not os.path.exists(fn):
            continue
        dd = json.load(open(fn))
        for it in dd["items"]:
            key = (it["mu"], it["b"], it["n0"])
            out.setdefault(key, {})[route] = {tuple(lr["top"]): lr for lr in it["leaf_results"]}
    return out


def main(argv):
    m, a0 = map(int, argv[0].split(","))
    sample = None
    only = None
    skip = None
    part = None
    i = 1
    while i < len(argv):
        if argv[i] == "--sample":
            sample = int(argv[i + 1]); i += 2
        elif argv[i] == "--part":
            part = tuple(map(int, argv[i + 1].split("/"))); i += 2
        elif argv[i] == "--skip":
            skip = tuple(map(int, argv[i + 1].split(","))); i += 2
        elif argv[i] == "--only":
            only = tuple(map(int, argv[i + 1].split(","))); i += 2
        else:
            raise SystemExit("bad arg")
    cert = load_census((m, a0))
    fails = 0
    for mu in range(4, m + 1):
        b = a0 + m - mu
        for n0 in range(3, mu):
            if only and (mu, n0) != only:
                continue
            if skip and (mu, n0) == skip:
                continue
            t0 = time.time()
            _, _, _, _, _, _, cells = item_data(mu, b, n0)
            ids = None
            if sample:
                step = max(1, len(cells) // sample)
                ids = list(range(0, len(cells), step))
            if part:
                ids = list(range(part[0], len(cells), part[1]))
            res, cells = run_item(mu, b, n0, ids)
            leafok = all(r["neg"] == 0 and r["pos"] > 0 for r in res.values())
            tots = [sum(r[k] for r in res.values()) for k in ("minors", "zero", "pos", "neg")]
            cmp = []
            for route, tab in sorted(cert.get((mu, b, n0), {}).items()):
                same_cells = (set(tab) == set(map(tuple, cells))) if ids is None else set(res) <= set(tab)
                if ids is not None:
                    print("    (partial run: %d of %d cells; certificate has %d cells, equal cell sets: %s)"
                          % (len(res), len(cells), len(tab), set(tab) == set(map(tuple, cells))))
                agree = same_cells and all(tab[c]["minors"] == r["minors"] and tab[c]["zero"] == r["zero"]
                                           and tab[c]["neg"] == r["neg"] and tab[c]["pos"] == r["pos"]
                                           for c, r in res.items())
                cmp.append("%s:%s" % (route, "agree" if agree else "DISAGREE"))
                if not agree:
                    fails += 1
            if not leafok:
                fails += 1
            print("[%s] (%d,%d) H^(%d,%d)_%d n0=%d N=%d: %s%d cells, minors %d, zero %d, pos %d, neg %d, "
                  "min pos/cell %d; per-cell vs certificate census %s (%.0f s)"
                  % ("PASS" if leafok else "FAIL", m, a0, mu, b, n0 - 1, n0, mu - n0,
                     "sample of " if ids is not None else "", len(res), *tots,
                     min(r["pos"] for r in res.values()), " ".join(cmp) or "n/a", time.time() - t0), flush=True)
    print("OWN CENSUS %s: %s (%d failures)" % (argv, "ALL PASS" if fails == 0 else "FAILURES", fails))
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1] == "--control":
        # K4d/K4e analogues on H^(6,12)_2 of chain (7,11)
        base, _ = run_item(6, 12, 3)
        fneg, _ = run_item(6, 12, 3, control="Fneg")
        gneg, _ = run_item(6, 12, 3, control=("gneg", 13, 7))
        s = lambda R, k: sum(r[k] for r in R.values())
        print("control base H^(6,12)_2: minors %d zero %d pos %d neg %d" % (s(base, "minors"), s(base, "zero"), s(base, "pos"), s(base, "neg")))
        print("control F column negated: neg %d (expected = base pos %d) -> %s" % (s(fneg, "neg"), s(base, "pos"), "REJECTED" if s(fneg, "neg") else "missed"))
        print("control gamma^[13,14]_7 negated: neg %d -> %s" % (s(gneg, "neg"), "REJECTED" if s(gneg, "neg") else "missed"))
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
