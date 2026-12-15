# Exact checks of the two prior-art routes to size-two monotonicity (no floats).
from itertools import permutations, combinations
from math import comb
N = 46  # rows/cols checked

# Eulerian E(n,k): perms of n+1 letters, k descents (same recurrence as Lean MC.E, integer coeffs)
E = [[0]*(N+8) for _ in range(N+8)]
E[0][0] = 1
for n in range(N+7):
    for k in range(N+8):
        E[n+1][k] = (k+1)*E[n][k] + ((n+2-k)*E[n][k-1] if k >= 1 else 0)
def e(n,k): return E[n][k] if 0 <= k < len(E[n]) else 0

# derangement-excedance d(h,j) by the bank recurrence
H = N+8
d = [[0]*(H+2) for _ in range(H+2)]
d[0][0] = 1
for h in range(1, H+1):
    for j in range(H+1):
        d[h+1][j] = j*d[h][j] + ((h+1-j)*d[h][j-1] if j >= 1 else 0) + (h*d[h-1][j-1] if j >= 1 else 0)
# brute force d and E for small sizes
for h in range(0, 9):
    cnt = [0]*(h+1)
    for p in permutations(range(h)):
        if any(p[i] == i for i in range(h)): continue
        cnt[sum(p[i] > i for i in range(h))] += 1
    assert all(cnt[j] == d[h][j] for j in range(h+1)), ('d brute', h)
for n in range(0, 8):
    cnt = [0]*(n+1)
    for p in permutations(range(n+1)):
        cnt[sum(p[i] > p[i+1] for i in range(n))] += 1
    assert all(cnt[k] == E[n][k] for k in range(n+1)), ('E brute', n)
print('brute force: d for h<=8 and E for n<=7 match recurrences')

# (i) Liu-Wang factorization E = P d, P(n,h)=C(n+1,h)
for n in range(N):
    for j in range(N):
        assert E[n][j] == sum(comb(n+1,h)*d[h][j] for h in range(n+2)), ('E=Pd', n, j)
print('E = P d exact for n,j <', N)

# (ii) every 2x2 minor of d (arbitrary rows h<h2, cols j<j2) >= 0 ; Gu-Wang adjacent form
neg = 0
for h, h2 in combinations(range(N), 2):
    for j, j2 in combinations(range(N), 2):
        if d[h][j]*d[h2][j2] - d[h][j2]*d[h2][j] < 0: neg += 1
print('negative 2x2 minors of d (rows,cols <', N, '):', neg)

# (iii) Cauchy-Binet transfer: D(n+1,c)-D(n,c) = sum_{S,T} C2(P[{n,n+1},S]) (C2(U)-I)[S,T] C2(d[T,J])
def det2(a,b,c_,d_): return a*d_ - b*c_
def D(n,c): return e(n,c)*e(n+1,c+1) - e(n,c+1)*e(n+1,c)
M = 30
U = [[1 if (j == i or j == i+1) else 0 for j in range(M+2)] for i in range(M+2)]
pairs = list(combinations(range(M+1), 2))
def C2(A, rows, cols): return det2(A(rows[0],cols[0]), A(rows[0],cols[1]), A(rows[1],cols[0]), A(rows[1],cols[1]))
Pf = lambda r,h: comb(r+1,h)
Uf = lambda a,b: U[a][b]
df = lambda a,b: d[a][b]
cb_bad = 0; cb_cnt = 0; coef_neg = 0
for n in range(0, 12):
    for c in range(0, 14):
        J = (c, c+1)
        tot = 0
        CU = {(S,T): C2(Uf, S, T) - (1 if S == T else 0) for S in pairs for T in pairs}
        coef_neg += sum(v < 0 for v in CU.values())
        for S in pairs:
            ps = C2(Pf, (n, n+1), S)
            if ps == 0: continue
            for T in pairs:
                u = CU[(S,T)]
                if u: tot += ps*u*C2(df, T, J)
        cb_cnt += 1
        if tot != D(n+1,c) - D(n,c): cb_bad += 1
print('Cauchy-Binet transfer identity mismatches:', cb_bad, 'of', cb_cnt, '; negative entries of C2(U)-I:', coef_neg)

# (iv) Mao route: Desnanot-Jacobi with column 0, B_n = E(n+1,c)-E(n,c)
def det3(m): return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
dj_bad = conv_bad = bpos_bad = tp3_neg = step_bad = c0_bad = 0
for n in range(0, N-4):
    for c in range(1, N-4):
        B  = lambda r: e(r+1,c) - e(r,c)
        Mx = [[e(r,0), e(r,c), e(r,c+1)] for r in (n, n+1, n+2)]
        dM = det3(Mx)
        if dM < 0: tp3_neg += 1
        if e(n+1,c)*dM != D(n+1,c)*B(n) - B(n+1)*D(n,c): dj_bad += 1
        if c <= n+2 and B(n+1) < B(n): conv_bad += 1
        if 1 <= c <= n+1 and B(n) <= 0: bpos_bad += 1
        # the deduction step: B_n>0, D_n>=0, B_{n+1}>=B_n, E(n+1,c)>0, detM>=0 => D_{n+1}>=D_n
        if 1 <= c <= n+1 and D(n+1,c) < D(n,c): step_bad += 1
    if D(n,0) != e(n+1,1) - e(n,1): c0_bad += 1
print('Desnanot-Jacobi mismatches:', dj_bad, '| convexity failures (c<=n+2):', conv_bad, '| B_n<=0 for 1<=c<=n+1:', bpos_bad)
print('negative 3x3 minors rows n..n+2 cols (0,c,c+1):', tp3_neg, '| D(n,0)!=B_n(1):', c0_bad, '| monotone failures:', step_bad)
# symbolic convexity formula: B_{n+1}-B_n = c*B_n(c) + (n+2-c)*B_n(c-1) + E(n+1,c-1)
f_bad = 0
for n in range(N-4):
    for c in range(1, n+3):
        Bc = lambda r, cc: e(r+1,cc) - e(r,cc)
        if Bc(n+1,c) - Bc(n,c) != c*Bc(n,c) + (n+2-c)*Bc(n,c-1) + e(n+1,c-1): f_bad += 1
print('convexity-formula mismatches:', f_bad)
