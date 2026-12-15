"""Fresh referee's own exact checks of MANUSCRIPT.md (sha256 ad652fdc...), written from the
manuscript's definitions without reading the authors' scripts. Exact int / Fraction / sympy.
Run from order-kernel/:  nice python3 -I -B referee3/round2/fresh_ms_checks.py"""
from fractions import Fraction as Fr
from itertools import combinations, permutations, combinations_with_replacement
from math import comb, factorial, prod
import random, re, sys, time
import sympy as sp

random.seed(151226)
T0 = time.time()
fails = 0
counts = {}
def check(tag, cond, info=''):
    global fails
    counts[tag] = counts.get(tag, 0) + 1
    if not cond:
        fails += 1
        if fails < 30:
            print('FAIL', tag, info)

MS = open('MANUSCRIPT.md', encoding='utf-8').read()

print('[%6.1f s] section: Eulerian numbers' % (time.time() - T0), flush=True)
# ---------- Eulerian numbers ----------
NMAX = 130
E = [[0] * (NMAX + 3) for _ in range(NMAX + 1)]
E[0][0] = 1
for n in range(1, NMAX + 1):
    for k in range(0, n + 1):
        E[n][k] = (k + 1) * E[n - 1][k] + (n - k + 1) * (E[n - 1][k - 1] if k >= 1 else 0)
def Ev(n, k):
    return E[n][k] if 0 <= k <= n else 0
# L0 against brute force
for n in range(0, 8):
    cnt = [0] * (n + 1)
    for w in permutations(range(n + 1)):
        cnt[sum(1 for i in range(n) if w[i] > w[i + 1])] += 1
    check('L0 brute force', cnt == [Ev(n, k) for k in range(n + 1)], n)
# Lean recurrence (Nat subtraction) equals L0
def lean_E(N):
    L = [[0] * (N + 3) for _ in range(N + 1)]
    L[0][0] = 1
    for n in range(N):
        L[n + 1][0] = L[n][0]
        for k in range(0, N + 1):
            L[n + 1][k + 1] = (k + 2) * L[n][k + 1] + max(n + 1 - k, 0) * L[n][k]
    return L
L = lean_E(40)
for n in range(41):
    for k in range(0, 42):
        check('Lean E == L0', L[n][k] == Ev(n, k), (n, k))
for n in range(0, 60):
    for k in range(-2, n + 3):
        check('L0 positivity iff 0<=k<=n', (Ev(n, k) > 0) == (0 <= k <= n))

print('[%6.1f s] section: cardinal B-splines by truncated powers' % (time.time() - T0), flush=True)
# ---------- cardinal B-splines by truncated powers ----------
def M(q, x):
    x = Fr(x); s = Fr(0)
    for i in range(q + 1):
        y = x - i
        t = (1 if y >= 0 else 0) if q == 1 else (y ** (q - 1) if y > 0 else 0)
        s += (-1) ** i * comb(q, i) * t
    return s / factorial(q - 1)
for N in range(0, 26):
    for k in range(-2, N + 3):
        check('L1 E=(N+1)! M_{N+2}(k+1)', Ev(N, k) == factorial(N + 1) * M(N + 2, k + 1), (N, k))
for q in range(2, 12):
    for _ in range(30):
        x = Fr(random.randint(-30, 30 * (q + 1)), 29)
        check('F3 symmetry', M(q, x) == M(q, q - x))
        check('F4 Cox-de Boor', (q - 1) * M(q, x) == x * M(q - 1, x) + (q - x) * M(q - 1, x - 1))

def det(mat):
    a = [list(map(Fr, r)) for r in mat]; n = len(a); d = Fr(1)
    for c in range(n):
        piv = next((i for i in range(c, n) if a[i][c] != 0), None)
        if piv is None: return Fr(0)
        if piv != c: a[c], a[piv] = a[piv], a[c]; d = -d
        d *= a[c][c]
        for i in range(c + 1, n):
            f = a[i][c] / a[c][c]
            if f:
                for k in range(c, n): a[i][k] -= f * a[c][k]
    return d
def idet(mat):   # Bareiss on ints
    a = [list(r) for r in mat]; n = len(a); sign = 1; prev = 1
    for c in range(n - 1):
        if a[c][c] == 0:
            sw = next((i for i in range(c + 1, n) if a[i][c] != 0), None)
            if sw is None: return 0
            a[c], a[sw] = a[sw], a[c]; sign = -sign
        for i in range(c + 1, n):
            for j in range(c + 1, n):
                a[i][j] = (a[i][j] * a[c][c] - a[i][c] * a[c][j]) // prev
        prev = a[c][c]
    return sign * a[n - 1][n - 1] if n else 1

def K(m, th, s):
    return det([[M(th + i, s[l]) for l in range(m)] for i in range(m)])
def G(p, k, s):
    m = len(s)
    return det([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
PAIRS = [(2, 1), (3, 4), (4, 5), (5, 7)]

print('[%6.1f s] section: S1 table' % (time.time() - T0), flush=True)
# ---------- S1 table ----------
s1 = MS[MS.index('### 5.2 S1'):MS.index('### 5.3 S2')]
cur = None; parsed = 0
for line in s1.splitlines():
    mm = re.match(r'^\| (\((\d),(\d)\))? *\| (\d+)/2 \| (\d+)/(\d+) \|$', line)
    if mm:
        if mm.group(1):
            cur = (int(mm.group(2)), int(mm.group(3)))
        m, th = cur; sig = Fr(int(mm.group(4)), 2)
        val = Fr(int(mm.group(5)), int(mm.group(6)))
        kv = K(m, th, [sig + l for l in range(m)])
        check('S1 table value', kv == val, (m, th, sig, kv))
        parsed += 1
check('S1 17 rows parsed', parsed == 17, parsed)
for m, th in PAIRS:
    vals = {Fr(2 * t + 1, 2): K(m, th, [Fr(2 * t + 1, 2) + l for l in range(m)]) for t in range(th)}
    check('S1 all positive', all(v > 0 for v in vals.values()))
    mn = min(vals.values())
    check('S1 min at theta-1/2 equals prod M(1/2)', mn == vals[Fr(2 * th - 1, 2)] == prod(M(th + l, Fr(1, 2)) for l in range(m)), (m, th))

print('[%6.1f s] section: S2 table' % (time.time() - T0), flush=True)
# ---------- S2 table ----------
s2 = MS[MS.index('### 5.3 S2'):MS.index('### 5.4')]
parsed = 0
for line in s2.splitlines():
    mm = re.match(r'^\| (\d) \| (\d) \| ([\d, ]+) \|$', line)
    if mm:
        m, n = int(mm.group(1)), int(mm.group(2))
        vals = [int(v) for v in mm.group(3).split(',')]
        mine = [idet([[Ev(n + i, k + j) for j in range(m)] for i in range(m)]) for k in range(n + 1)]
        check('S2 table row', vals == mine, (m, n, mine))
        parsed += len(vals)
check('S2 37 values parsed', parsed == 37, parsed)
th_of = {2: 1, 3: 4, 4: 5, 5: 7}
check('S2 covers exactly n<=theta-2', sorted(set((m, n) for m in (3, 4, 5) for n in range(th_of[m] - 1))) ==
      sorted(set((int(a), int(b)) for a, b in re.findall(r'^\| (\d) \| (\d) \|', s2, re.M))))

print('[%6.1f s] section: Theorem B directly for n+m-1 <= 120' % (time.time() - T0), flush=True)
# ---------- Theorem B directly for n+m-1 <= 120 ----------
for m in range(1, 6):
    for n in range(0, 121 - m + 1):
        for k in range(0, n + 1):
            check('Theorem B direct (n+m-1<=120)', idet([[Ev(n + i, k + j) for j in range(m)] for i in range(m)]) > 0, (m, n, k))

print('[%6.1f s] section: Theorem 1 directly: all minors of order <= 5, indices <= 11' % (time.time() - T0), flush=True)
# ---------- Theorem 1 directly: all minors of order <= 5, indices <= 11 ----------
IDX = range(12)
nmin = 0
for r in range(1, 6):
    for R in combinations(IDX, r):
        for Cc in combinations(IDX, r):
            d = idet([[Ev(a, b) for b in Cc] for a in R])
            adm = all(Cc[s] <= R[s] for s in range(r))
            check('Theorem 1 direct sign pattern', d >= 0 and ((d > 0) == adm), (R, Cc, d))
            nmin += 1
print('Theorem 1 direct: %d minors of order <= 5 with indices <= 11' % nmin)

print('[%6.1f s] section: Lemma T and the type-B sequence' % (time.time() - T0), flush=True)
# ---------- Lemma T and the type-B sequence ----------
def V(q):
    v = {0: 1}
    for qq in range(2, q + 1):
        v = {h: (2 * h + 1) * v.get(h, 0) + (2 * qq - 2 * h - 1) * v.get(h - 1, 0) for h in range(qq)}
    return [v[h] for h in range(q)]
check('V_4 = (1,23,23,1)', V(4) == [1, 23, 23, 1])
for q in range(1, 25):
    check('V_q(h) = 2^(q-1)(q-1)! M_q(h+1/2)', [Fr(x) for x in V(q)] == [2 ** (q - 1) * factorial(q - 1) * M(q, h + Fr(1, 2)) for h in range(q)], q)
z = sp.symbols('z')
for q in range(2, 26):
    P = sp.Poly(sum(c * z ** h for h, c in enumerate(V(q))), z)
    sqfree = sp.gcd(P, P.diff(z)).degree() == 0
    nreal = P.count_roots()            # distinct real roots (Sturm)
    nnonneg = P.count_roots(0, None)   # distinct real roots in [0, oo)
    check('P_q has q-1 distinct negative roots', P.degree() == q - 1 and sqfree and nreal == q - 1 and nnonneg == 0, q)
for p in range(1, 31):
    mu = {i: M(p, i + Fr(1, 2)) for i in range(-6, p + 6)}
    for m in range(1, 6):
        for h in range(0, p):
            d = det([[mu.get(h + j - l, 0) for j in range(m)] for l in range(m)])
            check('Lemma T det > 0', d > 0, (p, m, h))
# Lemma 3.1 (p = 1)
for _ in range(400):
    m = random.randint(1, 5); k = random.randint(-2, 4)
    s = sorted(set(Fr(random.randint(-10, 80), random.choice([1, 2, 4, 7])) for _ in range(m)))
    check('Lemma 3.1 G_1 in {0,1}', G(1, k, s) in (0, 1))

print('[%6.1f s] section: window argument and case split, literal matrices' % (time.time() - T0), flush=True)
# ---------- window argument and case split, literal matrices ----------
for m, th in PAIRS:
    for n in range(th - 1, th + 26):
        p = n + 2 - th
        for k in range(0, n + 1):
            Wn = [Fr(2 * t + 1, 2) for t in range(th) if 0 <= k + Fr(1, 2) - Fr(2 * t + 1, 2) <= p - 1]
            check('window nonempty', len(Wn) > 0, (m, th, n, k))
            if k <= th - 1:
                sig = k + Fr(1, 2)
            elif n - k <= th - 1:
                sig = k - n + th - Fr(1, 2)
            else:
                sig = th - Fr(1, 2)
            check('case sigma in window', sig in Wn, (m, th, n, k, sig))
            s = [sig + l for l in range(m)]
            check('K(s^sigma)>0 and G(s^sigma)>0 literal', K(m, th, s) > 0 and G(p, k, s) > 0, (m, th, n, k))

print('[%6.1f s] section: sharpness values (section 4.1)' % (time.time() - T0), flush=True)
# ---------- sharpness values (section 4.1) ----------
check('K33 value 1', K(3, 3, [Fr(15, 16), Fr(1), Fr(9, 8)]) == Fr(-75, 1073741824))
check('K33 value 2', K(3, 3, [Fr(31, 32), Fr(33, 32), Fr(9, 8)]) == Fr(-112868489, 105553116266496))
check('K44 value', K(4, 4, [Fr(2), Fr(57, 28), Fr(29, 14), Fr(59, 28)]) == Fr(-667041940325, 2202187113462984893005824))
check('K56 negative', K(5, 6, [Fr(83, 58), Fr(85, 58), Fr(3, 2), Fr(89, 58), Fr(91, 58)]) < 0)

print('[%6.1f s] section: top and zero-block counts' % (time.time() - T0), flush=True)
# ---------- top and zero-block counts ----------
for (m, th), (top, zb) in zip(PAIRS, [(3, 1), (56, 8), (330, 55), (3003, 455)]):
    D = th + m - 2
    tops = list(combinations_with_replacement(range(D + 1), m))
    check('top count', len(tops) == comb(D + m, m) == top, (m, th))
    check('zero-block count', sum(1 for c in tops if any(c[l] >= th + l for l in range(m))) == zb, (m, th))

print('[%6.1f s] section: C2 three-term identity on random integer matrices' % (time.time() - T0), flush=True)
# ---------- C2 three-term identity on random integer matrices ----------
for _ in range(600):
    m = random.randint(2, 5)
    rows_avail = list(range(m + 4))
    A = [[random.randint(-5, 5) for _ in range(m + 3)] for _ in rows_avail]
    beta = sorted(random.sample(range(m + 3), m))
    t = random.choice(beta); betap = [b for b in beta if b != t]
    pick = sorted(random.sample(rows_avail, m + 1))
    i, j, l = sorted(random.sample(pick, 3))
    om = [x for x in pick if x not in (i, j, l)][:m - 2]
    if len(om) < m - 2: continue
    def mn(rows, cols):
        rows = sorted(rows); return idet([[A[a][b] for b in cols] for a in rows])
    lhs = mn(om + [i, l], beta) * mn(om + [j], betap)
    rhs = mn(om + [i, j], beta) * mn(om + [l], betap) + mn(om + [j, l], beta) * mn(om + [i], betap)
    check('C2 identity', lhs == rhs)
    # transposed form
    AT = [list(c) for c in zip(*A)]
    alpha = sorted(random.sample(range(len(AT)), m)) if len(AT) >= m else None

print('[%6.1f s] section: R1 by exact symbolic integration over ordered cells (m <= 3)' % (time.time() - T0), flush=True)
# ---------- R1 by exact symbolic integration over ordered cells (m <= 3) ----------
def piece(q, c, x):
    """polynomial of M_q on the open cell (c, c+1), as a sympy expression in x"""
    if c < 0 or c >= q: return sp.Integer(0)
    if q == 1: return sp.Integer(1)
    return sum((-1) ** i * comb(q, i) * (x - i) ** (q - 1) for i in range(c + 1)) / sp.factorial(q - 1)
def R1_rhs(m, th, n, k):
    p = n + 2 - th
    S = sp.symbols('s0:%d' % m)
    total = sp.Integer(0)
    hi = th + m - 2
    for cells in combinations_with_replacement(range(0, hi + 1), m):
        Kmat = sp.Matrix(m, m, lambda i, l: piece(th + i, cells[l], S[l]))
        Gmat = sp.Matrix(m, m, lambda l, j: piece(p, k + j - cells[l], k + 1 + j - S[l]))
        f = sp.expand(Kmat.det() * Gmat.det())
        if f == 0: continue
        for l in reversed(range(m)):
            lo = S[l - 1] if (l > 0 and cells[l - 1] == cells[l]) else cells[l]
            f = sp.integrate(f, (S[l], lo, cells[l] + 1))
        total += f
    return prod(factorial(n + i + 1) for i in range(m)) * total
for (m, th, n, k) in [(2, 1, 0, 0), (2, 1, 3, 1), (2, 2, 4, 3), (3, 4, 3, 0), (3, 4, 3, 3), (3, 4, 5, 2), (3, 3, 4, 2), (3, 1, 2, 1)]:
    lhs = idet([[Ev(n + i, k + j) for j in range(m)] for i in range(m)])
    rhs = R1_rhs(m, th, n, k)
    check('R1 exact (sympy)', sp.Integer(lhs) == sp.nsimplify(rhs), (m, th, n, k, lhs, rhs))
    print('R1 (m,theta,n,k)=%s: D=%d, integral side=%s' % ((m, th, n, k), lhs, rhs))

print('[%6.1f s] section: verbatim quotes against literature/primary-quotes.md' % (time.time() - T0), flush=True)
# ---------- verbatim quotes against literature/primary-quotes.md ----------
PQ = open('literature/primary-quotes.md', encoding='utf-8').read()
def norm(s):
    return re.sub(r'\s+', ' ', s.replace('> ', ' ').replace('\n>', ' ')).strip()
PQn = norm(PQ)
def between(t, start, end):
    i = t.index(start); j = t.index(end, i + len(start)); return t[i:j + len(end)]
MSn = norm(MS)   # '> ' prefixes removed, whitespace collapsed
quotes = [
    between(MSn, 'A real (finite or infinite) matrix', 'nonnegative determinant.'),
    between(MSn, 'F. Brenti, Combinatorics and total positivity', '175–218.'),
    between(MSn, 'The Eulerian triangle is totally positive of order 3', 'is strictly positive.'),
    between(MSn, 'Let M = [M(n, k)]', 'is TP_r.'),
    between(MSn, 'However, because the AI-generated', 'of TP4.'),
]
nq = 0
for qn in quotes:
    nq += 1
    check('quote verbatim in primary-quotes.md', qn in PQn, qn[:80])
# the multi-paragraph conjecture block of section 1.2
blk = MS[MS.index('The setup and the conjecture:'):MS.index("Brenti's reference [25]")]
blk = norm(blk.split('\n', 1)[1].replace('>', ' ').replace('"', ' '))
check('conjecture block verbatim', blk in norm(PQ.replace('"', ' ')), blk[:80])
print('quotes checked:', nq + 1)
check('Mao thm 2.5 truncation remark matches', 'Mao notes after the proof that it applies to infinite lower triangular matrices through finite truncations' in PQ and 'Mao notes after the proof that it applies to infinite lower triangular matrices through' in MS)
check('PDF sha256 in 1.2 matches primary-quotes', 'b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b' in PQ and 'b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b' in MS)

for k in sorted(counts):
    print('%-50s %d' % (k, counts[k]))
print('TOTAL %d checks, %d failures, %.1f s' % (sum(counts.values()), fails, time.time() - T0))
print('ALL PASS' if fails == 0 else 'FAILURES')
sys.exit(1 if fails else 0)
