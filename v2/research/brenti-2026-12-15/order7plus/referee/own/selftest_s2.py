"""Referee check 1: conventions (B-splines, L1) and an independent recomputation of S2.

S2: D_m(n,k) = det(E(n+i,k+j))_{i,j<m} > 0 for all m <= r and 0 <= k <= n <= theta-2, compared with
the stored values in ../../certs/strict_r{r}_t{theta}.json.
"""
import itertools, json, os, sys
from fractions import Fraction
from math import factorial
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spl import piece, peval, M, M_cdb, E, det_bareiss, det_frac

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.join(HERE, "..", "..", "certs")
fails = 0


def check(name, ok, info=""):
    global fails
    print("[%s] %s %s" % ("PASS" if ok else "FAIL", name, info), flush=True)
    if not ok:
        fails += 1


# P0: E against a brute-force descent count
ok = True
for n in range(0, 8):
    cnt = [0] * (n + 1)
    for w in itertools.permutations(range(n + 1)):
        cnt[sum(1 for i in range(n) if w[i] > w[i + 1])] += 1
    ok &= all(cnt[k] == E(n, k) for k in range(n + 1))
check("E(n,k) equals the descent count of S_{n+1}, n <= 7", ok)

# P1: pieces equal truncated powers and Cox-de Boor; L1 E(N,k) = (N+1)! M_{N+2}(k+1)
ok = True
for q in range(2, 25):
    for c in range(-1, q + 1):
        for t in (Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(7, 9)):
            v = Fraction(peval(piece(q, c), t), factorial(q - 1))
            ok &= v == M(q, c + t)
            if q <= 18:
                ok &= v == M_cdb(q, c + t)
check("pieces of M_q (q<=24) equal truncated powers (and Cox-de Boor for q<=18)", ok)
ok = all(E(N, k) == factorial(N + 1) * M(N + 2, k + 1) for N in range(0, 40) for k in range(-2, N + 3))
check("L1: E(N,k) = (N+1)! M_{N+2}(k+1) for N < 40", ok)

# S2
for (r, th) in ((7, 11), (8, 13), (9, 15)):
    d = json.load(open(os.path.join(CERTS, "strict_r%d_t%d.json" % (r, th))))
    stored = d["S2_required_values"]
    cnt = 0
    allpos = True
    match = True
    mn = None
    for m in range(1, r + 1):
        rows = {e["n"]: e["D"] for e in stored[str(m)]}
        match &= sorted(rows) == list(range(0, th - 1))
        for n in range(0, th - 1):
            for k in range(0, n + 1):
                D = det_bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)])
                if m <= 4 and n <= 6:
                    assert D == det_frac([[E(n + i, k + j) for j in range(m)] for i in range(m)])
                cnt += 1
                allpos &= D > 0
                match &= int(rows[n][k]) == D
                mn = D if mn is None or D < mn else mn
    check("S2 r=%d theta=%d: %d values D_m(n,k), m<=%d, 0<=k<=n<=%d, all > 0, equal to stored"
          % (r, th, cnt, r, th - 2), allpos and match and cnt == r * th * (th - 1) // 2,
          "(min %d, count formula r*th*(th-1)/2 = %d)" % (mn, r * th * (th - 1) // 2))

# margin: D_m(n,k) > 0 for m <= 9, n <= 30 (sanity, overlaps the R1 range)
ok = all(det_bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)]) > 0
         for m in range(1, 10) for n in range(0, 31) for k in range(0, n + 1))
check("margin: D_m(n,k) > 0 for m <= 9, 0 <= k <= n <= 30", ok)

print("SELFTEST/S2: %s (%d failures)" % ("ALL PASS" if fails == 0 else "FAILURES", fails))
sys.exit(1 if fails else 0)
