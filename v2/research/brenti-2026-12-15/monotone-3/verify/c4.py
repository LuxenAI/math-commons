import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs import *
import itertools
PERMS = [(p, (1 if sum(1 for i in range(3) for j in range(i+1,3) if p[i]>p[j])%2==0 else -1)) for p in itertools.permutations(range(3))]
def i01(p): return pev(pint(p), Fr(1)) if p else Fr(0)
def ordered_int(a, h):
    if any(not x for x in h): return Fr(0)
    a0,a1,a2 = a
    if a0<a1<a2: return i01(h[0])*i01(h[1])*i01(h[2])
    if a0==a1<a2: return i01(pmul(h[1], pint(h[0])))*i01(h[2])
    if a0<a1==a2: return i01(h[0])*i01(pmul(h[2], pint(h[1])))
    H1 = pint(pmul(h[1], pint(h[0])))
    return i01(pmul(h[2], H1))
def full_int(h): return i01(h[0])*i01(h[1])*i01(h[2]) if all(h) else Fr(0)
def Bpoly(r, xj, a):   # M_r(xj - (a+u)) as poly in u
    p = piece(r, xj - a - 1)
    return pcomp_affine(list(p), 1, -1) if p else []
def Fpoly(i, a): return list(piece(4+i, a))
def Gpoly(i, a):
    p = list(piece(3+i, a))
    return pscale(pmul([Fr(a), Fr(1)], p), Fr(1, 3+i)) if p else []
def integrals(n, c, ordered=True):
    r = n - 1; x = [c+1+j for j in range(3)]
    lo = min(c+1-r, 0) - 1; hi = max(c+2, 5) + 1
    IF = Fr(0); IG = Fr(0)
    rng = range(lo, hi+1)
    cells = itertools.combinations_with_replacement(rng, 3) if ordered else itertools.product(rng, repeat=3)
    for a in cells:
        B = [[Bpoly(r, x[j], a[k]) for k in range(3)] for j in range(3)]
        F = [[Fpoly(i, a[k]) for k in range(3)] for i in range(3)]
        G = [[Gpoly(i, a[k]) for k in range(3)] for i in range(3)]
        for s1, g1 in PERMS:
            hb = [B[s1[k]][k] for k in range(3)]
            if not all(hb): continue
            for s2, g2 in PERMS:
                hF = [pmul(hb[k], F[s2[k]][k]) for k in range(3)]
                hG = [pmul(hb[k], G[s2[k]][k]) for k in range(3)]
                f = ordered_int if ordered else (lambda a_, h: full_int(h))
                IF += g1*g2*f(a, hF); IG += g1*g2*f(a, hG)
    if not ordered: IF /= 6; IG /= 6
    return IF, IG
allok = True
for n in range(2, 10):
    P = factorial(n+2)*factorial(n+3)*factorial(n+4)
    for c in range(0, n+4):
        IF, IG = integrals(n, c)
        theta = Fr((c+1)*(c+2)*(c+3), 6)
        lhs = S(n+1, c) - theta*S(n, c)
        rhs = P*(IF - IG/6)
        ok = (lhs == rhs) and (S(n+1,c) == P*IF) and ((c+1)*(c+2)*(c+3)*S(n,c) == P*IG)
        allok &= ok
        if n <= 3 or c <= 1:
            IF2, IG2 = integrals(n, c, ordered=False)
            ok2 = (IF2 == IF and IG2 == IG)
            allok &= ok2
        else: ok2 = '-'
        print(n, c, 'lhs', lhs, 'rhs', rhs, 'exact-match', ok, 'ordered==full/6', ok2, 'integral>=0', IF - IG/6 >= 0)
print('ALL C4 EXACT', allok)
