"""referee3 round 2: own exact checks, written from MANUSCRIPT.md (sha256 ad652fdc...) and
supplement/L4-PROOF.md only, without reading the authors' or earlier referees' scripts.
Run from order-kernel/:  nice python3 -I -B referee3/round2/my_checks2.py [--k57 NLEAVES]
Exact arithmetic only (int, Fraction; sympy only for the R1 integrals)."""
import sys, json, re, random, itertools, time
from fractions import Fraction as Fr
from math import comb, factorial

T0 = time.time()
NCHK = 0; NFAIL = 0
def ok(cond, msg):
    global NCHK, NFAIL
    NCHK += 1
    if not cond:
        NFAIL += 1
        print('FAIL', msg)
    return cond

# ---------- B-splines from the truncated-power formula (F1) ----------
def M(q, x):
    x = Fr(x)
    if x < 0 or x >= q: return Fr(0)
    s = Fr(0)
    for i in range(q + 1):
        if x >= i:
            s += (-1) ** i * comb(q, i) * (x - i) ** (q - 1)
    return s / factorial(q - 1)

def piece(q, c):
    """coefficients (low->high) of M_q on [c,c+1) as a polynomial in x"""
    if c < 0 or c >= q: return [Fr(0)] * q
    co = [Fr(0)] * q
    for i in range(c + 1):
        # (x-i)^{q-1}
        for e in range(q):
            co[e] += (-1) ** i * comb(q, i) * comb(q - 1, e) * (-i) ** (q - 1 - e)
    f = factorial(q - 1)
    return [v / f for v in co]

def det(A):
    """exact determinant by fraction-free Bareiss (ints) or Fraction elimination"""
    n = len(A)
    if n == 0: return 1
    if all(isinstance(v, int) for r in A for v in r):
        A = [list(r) for r in A]; sign = 1; prev = 1
        for k in range(n - 1):
            if A[k][k] == 0:
                for i in range(k + 1, n):
                    if A[i][k] != 0:
                        A[k], A[i] = A[i], A[k]; sign = -sign; break
                else:
                    return 0
            for i in range(k + 1, n):
                for j in range(k + 1, n):
                    A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
            prev = A[k][k]
        return sign * A[n - 1][n - 1]
    A = [[Fr(v) for v in r] for r in A]; d = Fr(1)
    for k in range(n):
        p = next((i for i in range(k, n) if A[i][k] != 0), None)
        if p is None: return Fr(0)
        if p != k: A[k], A[p] = A[p], A[k]; d = -d
        d *= A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] / A[k][k]
            if f:
                for j in range(k, n): A[i][j] -= f * A[k][j]
    return d

# ---------- Eulerian numbers ----------
def eulerian_table(N):
    E = [[0] * (N + 2) for _ in range(N + 1)]
    E[0][0] = 1
    for n in range(1, N + 1):
        for k in range(0, n + 1):
            E[n][k] = (k + 1) * E[n - 1][k] + ((n - k + 1) * E[n - 1][k - 1] if k >= 1 else 0)
    return E
EN = 40
E = eulerian_table(EN)
def Ev(n, k): return E[n][k] if 0 <= k <= n else 0

def brute_E(n, k):
    cnt = 0
    for w in itertools.permutations(range(n + 1)):
        if sum(1 for i in range(n) if w[i] > w[i + 1]) == k: cnt += 1
    return cnt

print('== L0 brute force (n<=6) and L1 (N<=30)')
for n in range(7):
    for k in range(n + 1):
        ok(brute_E(n, k) == Ev(n, k), f'L0 {n},{k}')
for N in range(31):
    for k in range(-2, N + 3):
        ok(Ev(N, k) == factorial(N + 1) * M(N + 2, k + 1), f'L1 {N},{k}')
# Lean definition (Nat subtraction) agrees with the recurrence
def E_lean(n, k, memo={}):
    if (n, k) in memo: return memo[(n, k)]
    if n == 0: v = 1 if k == 0 else 0
    elif k == 0: v = E_lean(n - 1, 0)
    else:
        nn, kk = n - 1, k - 1
        v = (kk + 2) * E_lean(nn, kk + 1) + max(nn + 1 - kk, 0) * E_lean(nn, kk)
    memo[(n, k)] = v; return v
for n in range(25):
    for k in range(30):
        ok(E_lean(n, k) == Ev(n, k), f'Lean E {n},{k}')

print('== (F3) symmetry, (F4) Cox-de Boor at rational points')
rng = random.Random(20261215)
for _ in range(600):
    q = rng.randint(2, 12); x = Fr(rng.randint(-20, 14 * 24), 24)
    ok(M(q, x) == M(q, q - x), 'F3')
    ok((q - 1) * M(q, x) == x * M(q - 1, x) + (q - x) * M(q - 1, x - 1), 'F4')

# ---------- kernel K and collocation factor G ----------
def K(m, th, s): return det([[M(th + i, s[l]) for l in range(m)] for i in range(m)])
def G(m, p, k, s): return det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])

PAIRS = {2: 1, 3: 4, 4: 5, 5: 7}
txt = open('MANUSCRIPT.md', encoding='utf-8').read()

print('== S1 table (17 values) against exact K at staircases')
sec = txt[txt.index('### 5.2 S1'):txt.index('### 5.3 S2')]
cur = None; nS1 = 0
for line in sec.splitlines():
    mm = re.match(r'^\| (\(\d,\d\))? ?\| (\d+)/2 \| (\d+)/(\d+) \|', line)
    if mm:
        if mm.group(1): cur = tuple(int(v) for v in re.findall(r'\d', mm.group(1)))
        m, th = cur; sig = Fr(int(mm.group(2)), 2); val = Fr(int(mm.group(3)), int(mm.group(4)))
        got = K(m, th, [sig + l for l in range(m)])
        ok(got == val, f'S1 {cur} {sig}: table {val} exact {got}'); nS1 += 1
        ok(got > 0, 'S1 positive')
ok(nS1 == 17, f'S1 parsed {nS1}')
for m, th in PAIRS.items():
    vals = {Fr(2 * i + 1, 2): K(m, th, [Fr(2 * i + 1, 2) + l for l in range(m)]) for i in range(th)}
    mn = min(vals, key=vals.get)
    prod = Fr(1)
    for l in range(m): prod *= M(th + l, Fr(1, 2))
    ok(mn == th - Fr(1, 2) and vals[mn] == prod, f'S1 min {m},{th}')
    ok(M(th, Fr(1,2)) == Fr(2) ** (1 - th) / factorial(th - 1), 'F2 half')

print('== S2 table (37 values)')
sec = txt[txt.index('### 5.3 S2'):txt.index('### 5.4')]
nS2 = 0
def Dm(m, n, k): return det([[Ev(n + i, k + j) for j in range(m)] for i in range(m)])
for line in sec.splitlines():
    mm = re.match(r'^\| (\d) \| (\d) \| ([\d, ]+) \|', line)
    if mm:
        m, n = int(mm.group(1)), int(mm.group(2)); vals = [int(v) for v in mm.group(3).split(',')]
        ok(len(vals) == n + 1, 'S2 row length')
        for k, v in enumerate(vals):
            ok(Dm(m, n, k) == v and v > 0, f'S2 {m},{n},{k}'); nS2 += 1
ok(nS2 == 37, f'S2 parsed {nS2}')
# S2 covers exactly n <= theta-2
for m, th in PAIRS.items():
    rows = re.findall(rf'^\| {m} \| (\d) \|', sec, re.M)
    ok(sorted(int(r) for r in rows) == list(range(max(th - 1, 0))), f'S2 range m={m}')

print('== D_m(n,k)>0 directly for n+m-1<=36 (cross-check, not the proof)')
for m in range(1, 6):
    for n in range(0, 37 - m + 1):
        for k in range(n + 1):
            ok(Dm(m, n, k) > 0, f'Dm {m},{n},{k}')

print('== sharpness negatives of section 4.1')
ok(K(3, 3, [Fr(15, 16), Fr(1), Fr(9, 8)]) == Fr(-75, 1073741824), 'K33 a')
ok(K(3, 3, [Fr(31, 32), Fr(33, 32), Fr(9, 8)]) == Fr(-112868489, 105553116266496), 'K33 b')
ok(K(4, 4, [Fr(2), Fr(57, 28), Fr(29, 14), Fr(59, 28)]) == Fr(-667041940325, 2202187113462984893005824), 'K44')
v56 = K(5, 6, [Fr(83, 58), Fr(85, 58), Fr(3, 2), Fr(89, 58), Fr(91, 58)])
ok(v56 < 0, 'K56'); print('  K_{5,6} value', v56)

print('== Lemma T determinants, type-B Eulerian numbers')
def V(q, h): return 2 ** (q - 1) * factorial(q - 1) * M(q, Fr(2 * h + 1, 2))
ok([V(4, h) for h in range(4)] == [1, 23, 23, 1], 'V4')
ok([V(5, h) for h in range(5)] == [1, 76, 230, 76, 1], 'V5')
for p in range(1, 31):
    mu = {i: M(p, Fr(2 * i + 1, 2)) for i in range(-6, p + 6)}
    for i in mu:
        ok((mu[i] > 0) == (0 <= i <= p - 1), 'mu support')
    for m in range(1, 6):
        for h in range(0, p):
            ok(det([[mu.get(h + j - l, Fr(0)) for j in range(m)] for l in range(m)]) > 0, f'LemT {p},{m},{h}')

print('== window argument: literal K(s^sigma)>0 and G(s^sigma)>0 for chosen sigma (n<=theta+45)')
for m, th in PAIRS.items():
    for n in range(th - 1, th + 46):
        p = n + 2 - th
        for k in range(n + 1):
            if k <= th - 1: sig = Fr(2 * k + 1, 2)
            elif n - k <= th - 1: sig = k - n + th - Fr(1, 2)
            else: sig = th - Fr(1, 2)
            ok(Fr(1, 2) <= sig <= th - Fr(1, 2) and 0 <= k + Fr(1, 2) - sig <= p - 1, f'window {m},{n},{k}')
            s = [sig + l for l in range(m)]
            if n <= th + 12 or k % 7 == 0:
                ok(G(m, p, k, s) > 0, f'G {m},{n},{k}')
            if k <= th - 1 or n - k <= th - 1:
                pass  # K(s^sigma) by S1 (checked above)
    # window nonempty for all n>=th-1 (pure interval arithmetic)
    for n in range(th - 1, th + 300):
        p = n + 2 - th
        for k in range(n + 1):
            W = [Fr(2 * i + 1, 2) for i in range(th) if 0 <= k + Fr(1, 2) - Fr(2 * i + 1, 2) <= p - 1]
            ok(len(W) > 0, 'W nonempty')

print('== top counts and zero-block counts (section 4.2)')
for m, th in PAIRS.items():
    D = th + m - 2
    tops = list(itertools.combinations_with_replacement(range(D + 1), m))
    zb = sum(1 for t in tops if any(t[l] >= th + l for l in range(m)))
    ok(len(tops) == comb(D + m, m), 'tops')
    print('  ', (m, th), len(tops), zb)
    ok((len(tops), zb) == {2: (3, 1), 3: (56, 8), 4: (330, 55), 5: (3003, 455)}[m], 'top/zero counts')

# ---------- certificate structure and leaf test ----------
def groups(pat):
    g = []; i = 0
    while i < len(pat):
        j = i
        while j + 1 < len(pat) and pat[j + 1] == pat[i]: j += 1
        g.append((i, j)); i = j + 1
    return g

def walk(cert, ti, visit):
    """parse tree[ti]; call visit(pattern, is_leaf). Returns number of codes consumed."""
    m = cert['m']; codes = cert['tree'][ti]; pos = [0]
    top = tuple((c, 0, 0) for c in cert['tops'][ti])
    def rec(pat):
        code = codes[pos[0]]; pos[0] += 1
        if code == -1:
            visit(pat, True); return
        visit(pat, False)
        a, b = next(g for g in groups(pat) if g[0] <= code <= g[1])
        c, num, L = pat[a]; r = b - a + 1
        IL = (c, 2 * num, L + 1); IR = (c, 2 * num + 1, L + 1)
        for kk in range(r, -1, -1):
            child = list(pat)
            for q in range(a, b + 1): child[q] = IL if q - a < kk else IR
            rec(tuple(child))
    rec(top)
    ok(pos[0] == len(codes), f'tree {ti} fully consumed')

def nminors(pat, D):
    v = 1
    for a, b in groups(pat): v *= comb(D + 1, b - a + 1)
    return v

TABLE45 = {2: (3, 0, 3, 0, 6, 1), 3: (56, 4, 65, 2, 7936, 8), 4: (330, 17, 375, 2, 686610, 55),
           5: (3003, 18, 3068, 1, 200121493, 455)}
SPLITMIN = {2: 0, 3: 220, 4: 9842, 5: 113454}

def bern_vectors(th, m, D, I):
    """Bernstein coefficient vectors b_j (j=0..D) of (M_th..M_{th+m-1}) on interval I, scaled to
    integers by one common positive factor."""
    c, num, L = I
    h = Fr(1, 2 ** L); x0 = c + num * h
    cols = []
    for i in range(m):
        co = piece(th + i, c)  # poly in x
        # substitute x = x0 + h t
        tco = [Fr(0)] * (D + 1)
        for e, a in enumerate(co):
            if a == 0: continue
            for f in range(e + 1):
                tco[f] += a * comb(e, f) * x0 ** (e - f) * h ** f
        b = [sum(comb(j, f) * tco[f] / comb(D, f) for f in range(j + 1)) for j in range(D + 1)]
        cols.append(b)
    vec = [[cols[i][j] for i in range(m)] for j in range(D + 1)]
    den = 1
    for v in vec:
        for x in v: den = den * x.denominator // __import__('math').gcd(den, x.denominator)
    return [[int(x * den) for x in v] for v in vec]

def bern_eval_check(th, m, D, I, vec, rng):
    c, num, L = I
    t = Fr(rng.randint(0, 999), 1000)
    x = c + (num + t) / Fr(2 ** L)
    # vec is scaled; compare ratios via one unscaled evaluation
    vals = [sum(vec[j][i] * comb(D, j) * t ** j * (1 - t) ** (D - j) for j in range(D + 1)) for i in range(m)]
    true = [M(th + i, x) for i in range(m)]
    # common scale factor
    nz = [(a, b) for a, b in zip(vals, true) if b != 0]
    if not nz: return all(v == 0 for v in vals)
    lam = nz[0][0] / nz[0][1]
    return lam > 0 and all(a == lam * b for a, b in zip(vals, true))

def leaf_minors(th, m, D, pat, cache):
    """yield all det[b_J] for the leaf pattern"""
    vecs = []
    for I in pat:
        if I not in cache: cache[I] = bern_vectors(th, m, D, I)
        vecs.append(cache[I])
    gs = groups(pat)
    choices = [list(itertools.combinations(range(D + 1), b - a + 1)) for a, b in gs]
    for combo in itertools.product(*choices):
        cols = []
        for (a, b), J in zip(gs, combo):
            for q, j in zip(range(a, b + 1), J): cols.append(vecs[q][j])
        # matrix rows = functions, columns = positions
        yield det([[cols[l][i] for l in range(m)] for i in range(m)])

K57_SAMPLE = 0
if '--k57' in sys.argv: K57_SAMPLE = int(sys.argv[sys.argv.index('--k57') + 1])

for m, th in PAIRS.items():
    fn = f'certifier/cert_m{m}_a{th}.json'
    cert = json.load(open(fn))
    D = th + m - 2
    ok((cert['m'], cert['a'], cert['D']) == (m, th, D), 'header')
    ok([tuple(t) for t in cert['tops']] == list(itertools.combinations_with_replacement(range(D + 1), m)), 'tops order')
    st = dict(leaves=0, splits=0, maxL=0, lm=0, sm=0, allzero=0)
    leaves = []
    def visit(pat, leaf, st=st, leaves=leaves, D=D):
        if leaf:
            st['leaves'] += 1; st['lm'] += nminors(pat, D); leaves.append(pat)
            st['maxL'] = max(st['maxL'], max(I[2] for I in pat))
        else:
            st['splits'] += 1; st['sm'] += nminors(pat, D)
    for ti in range(len(cert['tops'])): walk(cert, ti, visit)
    got = (len(cert['tops']), st['splits'], st['leaves'], st['maxL'], st['lm'])
    ok(got == TABLE45[m][:5], f'4.5 table {m}: {got}')
    ok(st['sm'] == SPLITMIN[m], f'4.7 split minors {m}: {st["sm"]}')
    print(f'  ({m},{th}) tops={got[0]} splits={got[1]} leaves={got[2]} maxL={got[3]} leafminors={got[4]} splitminors={st["sm"]}')
    # leaf test: full for m<=4, a sample for m=5
    cache = {}
    if m <= 4:
        sample = leaves
    else:
        rr = random.Random(57)
        split_leaves = [p for p in leaves if any(I[2] > 0 for I in p)]
        sample = rr.sample(split_leaves, min(len(split_leaves), K57_SAMPLE // 2)) + rr.sample(leaves, K57_SAMPLE - K57_SAMPLE // 2) if K57_SAMPLE else []
    neg = 0; tot = 0; zeroleaves = 0
    for pat in sample:
        allz = True
        for v in leaf_minors(th, m, D, pat, cache):
            tot += 1
            if v < 0: neg += 1
            if v != 0: allz = False
        zeroleaves += allz
    for I in list(cache)[:50]:
        ok(bern_eval_check(th, m, D, I, cache[I], rng), f'Bernstein vectors {m} {I}')
    ok(neg == 0, f'leaf test {m}: {neg} negative of {tot}')
    if m <= 4: ok(zeroleaves == TABLE45[m][5], f'all-zero leaves {m}: {zeroleaves}')
    print(f'  ({m},{th}) leaves tested={len(sample)} minors={tot} negative={neg} all-zero leaves={zeroleaves}')

print('== negative control: all-leaf (3,3) certificate has a negative minor')
cache = {}
negs = 0
for t in itertools.combinations_with_replacement(range(3 + 1), 3):
    pat = tuple((c, 0, 0) for c in t)
    negs += sum(1 for v in leaf_minors(3, 3, 4, pat, cache) if v < 0)
ok(negs > 0, 'negctl (3,3)'); print('  negative minors in all-leaf (3,3):', negs)

print('== R1 exact integration (sympy), small cases')
import sympy as sp
def R1_rhs(m, th, n, k):
    p = n + 2 - th
    S = sp.symbols('s0:%d' % m)
    D = th + m - 2
    tot = sp.Integer(0)
    def mpiece(q, c, x):
        co = piece(q, c)
        return sum(sp.Rational(a.numerator, a.denominator) * x ** e for e, a in enumerate(co))
    for cells in itertools.combinations_with_replacement(range(D + 1), m):
        Kmat = sp.Matrix(m, m, lambda i, l: mpiece(th + i, cells[l], S[l]))
        # G: argument k+1+j-s_l lies in (k+j-c_l, k+j-c_l+1) -> piece on cell k+j-c_l
        Gmat = sp.Matrix(m, m, lambda l, j: mpiece(p, k + j - cells[l], k + 1 + j - S[l]))
        f = sp.expand(Kmat.det() * Gmat.det())
        if f == 0: continue
        for l in range(m - 1, -1, -1):
            lo = S[l - 1] if l > 0 and cells[l - 1] == cells[l] else cells[l]
            f = sp.integrate(f, (S[l], lo, cells[l] + 1))
        tot += f
    return sp.nsimplify(tot) * sp.prod([sp.factorial(n + i + 1) for i in range(m)])
for (m, th, n, k) in [(2, 1, 0, 0), (2, 1, 3, 1), (2, 2, 3, 2), (3, 4, 3, 0), (3, 4, 4, 2), (3, 3, 4, 2), (3, 2, 2, 1)]:
    lhs = Dm(m, n, k); rhs = R1_rhs(m, th, n, k)
    ok(sp.Integer(lhs) == rhs, f'R1 {(m, th, n, k)} {lhs} vs {rhs}')
    print('  R1', (m, th, n, k), lhs, 'EQUAL' if sp.Integer(lhs) == rhs else 'DIFF')

print('== C2 three-term identity and transpose, random integer matrices')
def minor(A, rows, cols): return det([[A[r][c] for c in cols] for r in rows])
for _ in range(400):
    m = rng.randint(2, 5); nr = m + rng.randint(1, 4); nc = m + rng.randint(0, 3)
    A = [[rng.randint(-5, 5) for _ in range(nc)] for _ in range(nr)]
    beta = sorted(rng.sample(range(nc), m)); t = rng.choice(beta); betap = [b for b in beta if b != t]
    rows = sorted(rng.sample(range(nr), m + 1)); i, j, l = sorted(rng.sample(rows, 3))
    om = [r for r in rows if r not in (i, j, l)][:m - 2]
    if len(om) < m - 2: continue
    R = lambda *xs: sorted(om + list(xs))
    lhs = minor(A, R(i, l), beta) * minor(A, R(j), betap)
    rhs = minor(A, R(i, j), beta) * minor(A, R(l), betap) + minor(A, R(j, l), beta) * minor(A, R(i), betap)
    ok(lhs == rhs, 'C2')

print('== Theorem 1 directly: all minors of order <=5 with indices <=10 (sign pattern)')
NI = 11; cnt = 0
for r in range(1, 6):
    for al in itertools.combinations(range(NI), r):
        for be in itertools.combinations(range(NI), r):
            v = det([[Ev(a, b) for b in be] for a in al])
            adm = all(b <= a for a, b in zip(al, be))
            ok(v >= 0 and ((v > 0) == adm), f'Thm1 {al} {be}'); cnt += 1
print('  minors checked:', cnt)

print('== C1/C3 counterexample of section 6.3')
Lc = [[1, 0, 0], [1, 1, 0], [1, 1, 1]]
ok(minor(Lc, [1, 2], [0, 1]) == 0, 'converse counterexample')
ok(all(minor(Lc, al, be) >= 0 for r in range(1, 4) for al in itertools.combinations(range(3), r) for be in itertools.combinations(range(3), r)), 'Lc TN')

print(f'TOTAL {NCHK} checks, {NFAIL} failures, {time.time() - T0:.1f} s')
sys.exit(1 if NFAIL else 0)
