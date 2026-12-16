"""Referee's exact check of the bookkeeping in Theorem G Step 2 (pushing), Step 4 and of the Plucker identity.
Part A (combinatorial, all 2<=m<=9, m+1<=a<=m+6): for random s in Omega°_{m,a} with N>=1 (below-points sometimes
  at integers, beyond-points near the bounds), run the n0 pushes with j_c = a - h tau_c and check that every
  configuration fed to (B) lies in Omega°_{m-1,a+1}, every configuration fed to the induction lies in
  Omega°_{m,a} with N-1 beyond-points, the pushed configuration lies in Omega°_{m,a} with N beyond-points,
  i<j<l and j above all current below-points; final cluster lies in (a-1,a); Step-4 inputs lie where claimed.
Part B (exact values, (m,a) in {(3,9),(4,8),(5,7)}): along the same chains, the Plucker identity holds exactly and
  K_1(w+j)>0, K_1(s-q0)>0, K_1(s-x1)>0, K(s with x1->j)>0, and K>0 at the final cluster for some h.
Part C: Plucker identity (any deleted row, any positions of i<j<l relative to omega) for random integer matrices.
usage: python3 -I -B check_gluing.py"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from mybs import piece

PC = {}
def Mf(q, v):
    """M_q(v) for Fraction v using referee pieces (coefficients in global x)."""
    if v <= 0 or v >= q:
        return Fr(0)
    j = int(v)  # floor for v>0
    key = (q, j)
    if key not in PC:
        p = piece(q, j)
        PC[key] = [Fr(int(c.p), int(c.q)) for c in reversed(p.all_coeffs())]
    r = Fr(0)
    for c in reversed(PC[key]):
        r = r * v + c
    return r

def det(A):
    A = [list(r) for r in A]; n = len(A); d = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None: return Fr(0)
        if p != c: A[c], A[p] = A[p], A[c]; d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for cc in range(c, n): A[r][cc] -= f * A[c][cc]
    return d

def Kf(rows, pts):
    pts = sorted(pts); assert len(set(pts)) == len(pts)
    return det([[Mf(q, p) for p in pts] for q in rows])

def in_omega_open(pts, m, a):
    p = sorted(pts)
    if len(p) != m or len(set(p)) != m or p[0] <= 0: return False
    if any(p[l] >= a + l for l in range(m)): return False
    if any(v == a + t for v in p for t in range(m)): return False
    return True

def n_beyond(pts, a):
    return sum(1 for v in pts if v > a)

rng = random.Random(4242)
def rand_config(m, a):
    n0 = rng.randint(1, m - 1); N = m - n0
    while True:
        below = set()
        while len(below) < n0:
            if rng.random() < 0.3:
                below.add(Fr(rng.randint(1, a - 1)))          # integer below-points are allowed in Omega°
            else:
                below.add(Fr(rng.randint(1, 10 ** 4 * a - 1), 10 ** 4))
        xs = []
        for r in range(1, N + 1):
            hi = a + n0 + r - 1
            lo = xs[-1] if xs else Fr(a)
            if rng.random() < 0.3:
                v = hi - Fr(1, 10 ** rng.randint(3, 6))       # near the Omega bound
            else:
                v = lo + (hi - lo) * Fr(rng.randint(1, 999), 1000)
            if v.denominator == 1: v += Fr(1, 10 ** 7)
            xs.append(v)
        s = sorted(below) + xs
        if in_omega_open(s, m, a) and n_beyond(s, a) == N:
            return sorted(below), xs

def chain(m, a, values):
    rowsU = list(range(a, a + m)); rowsU1 = rowsU[1:]
    below, xs = rand_config(m, a); n0 = len(below); N = len(xs)
    tau = [Fr(n0 - c) + Fr(rng.randint(0, 9), 10) for c in range(n0)]  # strictly decreasing, positive
    h = min(Fr(1), a - below[-1]) / (2 * tau[0])
    cur_b = list(below)
    for c in range(n0):
        jc = a - h * tau[c]
        i, l = cur_b[0], xs[0]
        assert i < jc < l and jc > max(cur_b) and jc < a
        cur = cur_b + xs
        omega = [p for p in cur if p not in (i, l)]
        w_j = omega + [jc]; s_mq0 = [p for p in cur if p != i]; s_mx1 = [p for p in cur if p != l]
        s_x1j = [p for p in cur if p != l] + [jc]; s_new = [p for p in cur if p != i] + [jc]
        assert in_omega_open(cur, m, a)
        for cfg in (w_j, s_mq0, s_mx1):
            assert in_omega_open(cfg, m - 1, a + 1), ("(B) input outside Omega°_{m-1,a+1}", m, a, cfg)
        assert in_omega_open(s_x1j, m, a) and n_beyond(s_x1j, a) == N - 1
        assert in_omega_open(s_new, m, a) and n_beyond(s_new, a) == N
        if values:
            k1wj, k1q0, k1x1 = Kf(rowsU1, w_j), Kf(rowsU1, s_mq0), Kf(rowsU1, s_mx1)
            ks, kx1j, knew = Kf(rowsU, cur), Kf(rowsU, s_x1j), Kf(rowsU, s_new)
            assert ks * k1wj == kx1j * k1q0 + knew * k1x1, "Plucker identity fails"
            assert k1wj > 0 and k1q0 > 0 and k1x1 > 0 and kx1j > 0, ("sign claim fails", m, a, cur)
            assert ks > 0 and knew > 0
        cur_b = cur_b[1:] + [jc]
    assert cur_b == [a - h * t for t in tau] and all(a - 1 < v < a for v in cur_b)
    if n0 == 1: assert in_omega_open(xs, m - 1, a + 1)
    if n0 == 2: assert in_omega_open([Fr(a)] + xs, m - 1, a + 1)
    if n0 >= 3:
        assert all(v.denominator != 1 for v in xs) and all(xs[r - 1] < a + n0 + r - 1 for r in range(1, N + 1))
    if values:
        hh = h
        for _ in range(30):
            if Kf(rowsU, [a - hh * t for t in tau] + xs) > 0: break
            hh /= 4
        else:
            raise AssertionError("cluster configuration not positive")
    return n0

def part_c(trials=300):
    for _ in range(trials):
        m = rng.randint(2, 7)
        A = [[rng.randint(-9, 9) for _ in range(m + 1)] for _ in range(m)]   # m rows, m+1 'points' (columns)
        cols = list(range(m + 1)); rng.shuffle(cols)
        i, j, l = sorted(cols[:3]); omega = sorted(cols[3:])
        drop = rng.randrange(m)
        def D(rows, cs):
            cs = sorted(cs); return det([[Fr(A[r][c]) for c in cs] for r in rows])
        full = list(range(m)); part = [r for r in full if r != drop]
        lhs = D(full, omega + [i, l]) * D(part, omega + [j])
        rhs = D(full, omega + [i, j]) * D(part, omega + [l]) + D(full, omega + [j, l]) * D(part, omega + [i])
        assert lhs == rhs
    print(f"Part C: Plucker identity exact on {trials} random integer matrices (random deleted row, random positions): OK")

if __name__ == "__main__":
    cnt = 0
    for m in range(2, 10):
        for a in range(m + 1, m + 7):
            for _ in range(40):
                chain(m, a, False); cnt += 1
    print(f"Part A: {cnt} pushing chains, 2<=m<=9, m+1<=a<=m+6: all region memberships OK", flush=True)
    from collections import Counter
    for (m, a, T) in [(3, 9, 200), (4, 8, 200), (5, 7, 200)]:
        hist = Counter(chain(m, a, True) for _ in range(T))
        print(f"Part B: (m,a)=({m},{a}) {T} chains with exact values (n0 histogram {dict(sorted(hist.items()))}): OK", flush=True)
    part_c()
