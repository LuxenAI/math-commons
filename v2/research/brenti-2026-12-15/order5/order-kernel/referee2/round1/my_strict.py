#!/usr/bin/env python3
"""Referee-2 exact checks of the non-certificate computations of MANUSCRIPT.md.

Written independently from the definitions; nothing is imported from the authors' code.
 P  : M_q pieces (F1), symmetry (F3), Cox-de Boor (F4) at rational points.
 S1 : K_{m,a0}(sigma, sigma+1, ...) for sigma in Sigma_{a0}; compared with the table of section 5.2;
      the value at sigma = a0-1/2 equals prod_l M_{a0+l}(1/2).
 S2 : D_m(n,k) for n <= a0-2, compared with the table of section 5.3; plus D_m(n,k) > 0 for
      all 0<=k<=n<=80, m<=5 (a range independent of the theory).
 T  : Lemma T determinants det[mu_{h+j-l}] > 0 for p<=45, m<=5, 0<=h<=p-1; also = G(s^sigma)
      computed literally as det[M_p(k+1+j-sigma-l)] for the window sigma of section 5.1.
 W  : window W(n,k) nonempty and the three-case split of section 5.1 for a0-1<=n<=a0+200.
 Z  : zero-block counts of section 4.2.
 N  : the sharpness values of section 4.1.
"""
from fractions import Fraction as Fr
from math import comb, factorial
from itertools import combinations_with_replacement
import random, sys

def M(q, x):
    x = Fr(x)
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if y >= 0:
            s += (-1) ** i * comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / factorial(q - 1)

def det(A):
    A = [[Fr(x) for x in r] for r in A]
    n = len(A); d = Fr(1)
    for i in range(n):
        p = next((r for r in range(i, n) if A[r][i] != 0), None)
        if p is None: return Fr(0)
        if p != i: A[i], A[p] = A[p], A[i]; d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for c in range(i, n): A[r][c] -= f * A[i][c]
    return d

def bareiss(A):
    A = [list(r) for r in A]; n = len(A); sgn = 1; prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            p = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if p is None: return 0
            A[k], A[p] = A[p], A[k]; sgn = -sgn
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sgn * A[n - 1][n - 1]

NMAX = 90
E = {(0, 0): 1}
for n in range(1, NMAX + 1):
    for k in range(n + 1):
        E[(n, k)] = (k + 1) * E.get((n - 1, k), 0) + (n - k + 1) * E.get((n - 1, k - 1), 0)
def e(n, k): return E.get((n, k), 0)
def Dm(m, n, k): return bareiss([[e(n + i, k + j) for j in range(m)] for i in range(m)])

A0 = {2: 1, 3: 4, 4: 5, 5: 7}
rng = random.Random(1)
out = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True)

# P
for q in range(2, 16):
    for _ in range(20):
        x = Fr(rng.randrange(-300, 300 * (q + 1)), 97)
        assert M(q, x) == M(q, q - x)
        assert (q - 1) * M(q, x) == x * M(q - 1, x) + (q - x) * M(q - 1, x - 1)
for N in range(0, 40):
    for k in range(-2, N + 3):
        assert factorial(N + 1) * M(N + 2, k + 1) == e(N, k)
say('P: symmetry, Cox-de Boor (q<=15) and L1 (N<40) OK')

# S1
S1_TABLE = {
 (2,1): ['1/2'],
 (3,4): ['14543/23592960','1752553/35389440','161381/35389440','1/70778880'],
 (4,5): ['58749419713/43834436222976000','15244945642823/8766887244595200','12374651903669/8766887244595200','921011003/1753377448919040','1/43834436222976000'],
 (5,7): ['120743461893573464308577/211840722338223087420130197504000000','2135369492838766704688373083/7565740083507967407861792768000000','992388441266802367362877639/24018222487326880659878707200000','19615882712588356459376219/1667932117175477823602688000000','1377611512928025322390921/360273337309903209898180608000000','130851027253892489/2521913361169322469287264256000000','1/211840722338223087420130197504000000'],
}
for m, a0 in A0.items():
    vals = []
    for t in range(a0):
        sig = Fr(2 * t + 1, 2)
        K = det([[M(a0 + i, sig + l) for l in range(m)] for i in range(m)])
        vals.append(K)
        assert K > 0
    assert [Fr(x) for x in S1_TABLE[(m, a0)]] == vals, (m, a0)
    prod = Fr(1)
    for l in range(m): prod *= M(a0 + l, Fr(1, 2))
    assert vals[-1] == prod and min(vals) == vals[-1]
    say('S1 (%d,%d): %d values match the table, all > 0, min at a0-1/2 = prod M(1/2)' % (m, a0, len(vals)))

# S2
S2_TABLE = {
 (3,0):[1],(3,1):[23,1],(3,2):[235,620,1],
 (4,0):[1],(4,1):[425,1],(4,2):[33145,26525,1],(4,3):[1472345,38215345,905765,1],
 (5,0):[1],(5,1):[18129,1],(5,2):[18349681,2519664,1],(5,3):[6950657889,80290157311,186123259,1],
 (5,4):[1664634164641,513156784110964,122246093136916,10119247684,1],
 (5,5):[310564487722209,1478973953220342138,9213581459091026136,106152847629819480,461102826618,1],
}
for (m, n), row in S2_TABLE.items():
    assert [Dm(m, n, k) for k in range(n + 1)] == row, (m, n)
assert sorted(S2_TABLE) == [(m, n) for m in (3, 4, 5) for n in range(A0[m] - 1)]
say('S2: all %d tabulated values match and cover n<=a0-2 exactly' % sum(len(r) for r in S2_TABLE.values()))
cnt = 0
for m in range(1, 6):
    for n in range(0, NMAX - m + 2):
        for k in range(n + 1):
            assert Dm(m, n, k) > 0; cnt += 1
say('S2+: D_m(n,k) > 0 for m<=5, 0<=k<=n, n+m-1<=%d (%d minors)' % (NMAX, cnt))

# T
cntT = 0
for p in range(1, 46):
    mu = {i: M(p, Fr(2 * i + 1, 2)) for i in range(-6, p + 6)}
    for i in mu: assert (mu[i] > 0) == (0 <= i <= p - 1)
    for m in range(1, 6):
        for h in range(0, p):
            d = det([[mu.get(h + j - l, Fr(0)) for j in range(m)] for l in range(m)])
            assert d > 0; cntT += 1
say('T: %d Lemma-T determinants (p<=45, m<=5, 0<=h<=p-1) all > 0' % cntT)

# W + literal G at the chosen staircase, plus the case split
cntW = 0
for m, a0 in A0.items():
    for n in range(a0 - 1, a0 + 201):
        p = n + 2 - a0
        for k in range(n + 1):
            win = [Fr(2 * t + 1, 2) for t in range(a0) if 0 <= k + Fr(1, 2) - Fr(2 * t + 1, 2) <= p - 1]
            assert win, (m, n, k)
            if k <= a0 - 1: sig = k + Fr(1, 2); case = 1
            elif n - k <= a0 - 1: sig = k - n + a0 - Fr(1, 2); case = 2
            else: sig = a0 - Fr(1, 2); case = 3
            assert sig in win
            if n <= a0 + 25:
                G = det([[M(p, k + 1 + j - sig - l) for j in range(m)] for l in range(m)])
                assert G > 0
                if case == 1: assert G == M(p, Fr(1, 2)) ** m
                if case == 2: assert G == M(p, p - Fr(1, 2)) ** m
            cntW += 1
say('W: window nonempty, case-split sigma in window, literal G(s^sigma)>0 (n<=a0+25): %d (m,n,k)' % cntW)

# Z
for m, a0 in A0.items():
    D = a0 + m - 2
    tops = list(combinations_with_replacement(range(D + 1), m))
    z = sum(1 for c in tops if any(c[l] >= a0 + l for l in range(m)))
    say('Z (%d,%d): tops=%d, tops with some c_l>=a0+l: %d' % (m, a0, len(tops), z))

# N: sharpness values
def K(m, a, s): return det([[M(a + i, x) for x in s] for i in range(m)])
v1 = K(3, 3, [Fr(15, 16), Fr(1), Fr(9, 8)])
v2 = K(3, 3, [Fr(31, 32), Fr(33, 32), Fr(9, 8)])
v3 = K(4, 4, [Fr(2), Fr(57, 28), Fr(29, 14), Fr(59, 28)])
v4 = K(5, 6, [Fr(83, 58), Fr(85, 58), Fr(3, 2), Fr(89, 58), Fr(91, 58)])
say('N: K33 =', v1, ';', v2, '; K44 =', v3, '; K56 =', v4)
assert v1 == Fr(-75, 1073741824) and v2 == Fr(-112868489, 105553116266496) and v3 < 0 and v4 < 0
say('ALL MY_STRICT CHECKS PASSED')
