import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs import *
import itertools, json
from math import comb
CERT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../runs/brenti-monotone-3/20261215-071239-647a/work/cert/bspline_V.json')
PERMS = [(p, (1 if sum(1 for i in range(3) for j in range(i+1,3) if p[i]>p[j])%2==0 else -1)) for p in itertools.permutations(range(3))]
def tprod(cols):
    r = {}
    for e0,c0 in enumerate(cols[0]):
        if c0 == 0: continue
        for e1,c1 in enumerate(cols[1]):
            if c1 == 0: continue
            for e2,c2 in enumerate(cols[2]):
                if c2 == 0: continue
                r[(e0,e1,e2)] = r.get((e0,e1,e2),0) + c0*c1*c2
    return r
def tacc(A, B, s):
    for k,v in B.items(): A[k] = A.get(k,0) + s*v
def clean(A): return {k:v for k,v in A.items() if v != 0}
def Fp(i,a): return list(piece(4+i,a))
def Gp(i,a):
    p = list(piece(3+i,a)); return pscale(pmul([Fr(a),Fr(1)],p),Fr(1,3+i)) if p else []
def Vcell(a):
    R = {}
    for s, g in PERMS:
        cf = [Fp(s[k],a[k]) for k in range(3)]
        if all(cf): tacc(R, tprod(cf), g)
        cg = [Gp(s[k],a[k]) for k in range(3)]
        if all(cg): tacc(R, tprod(cg), Fr(-g,6))
    return clean(R)
def div_lin(P, i, j):
    """Divide P by (u_j - u_i) via synthetic division in u_j; return quotient, assert zero remainder."""
    # group by u_j exponent
    deg = max((m[j] for m in P), default=0)
    coeff = [dict() for _ in range(deg+1)]  # coeff[e] : poly in other vars (as full monomial with m[j]=0)
    for m, v in P.items():
        mm = list(m); e = mm[j]; mm[j] = 0; coeff[e][tuple(mm)] = coeff[e].get(tuple(mm),0) + v
    # synthetic division by (u_j - u_i): root u_j = u_i
    def mul_ui(A):
        out = {}
        for m, v in A.items():
            mm = list(m); mm[i] += 1; out[tuple(mm)] = v
        return out
    Q = [None]*deg
    carry = {}
    for e in range(deg, 0, -1):
        cur = dict(coeff[e]); tacc(cur, mul_ui(carry), 1); cur = clean(cur)
        Q[e-1] = cur; carry = cur
    rem = dict(coeff[0]); tacc(rem, mul_ui(carry), 1); rem = clean(rem)
    assert not rem, ('not divisible', i, j)
    out = {}
    for e, A in enumerate(Q):
        for m, v in A.items():
            mm = list(m); mm[j] = e; out[tuple(mm)] = out.get(tuple(mm),0) + v
    return clean(out)
def degs(P): return [max((m[k] for m in P), default=0) for k in range(3)]
def bern(P, dg, box):
    """Bernstein coefficients of P on box (degree dg), dimension by dimension."""
    # affine substitution u_k = lo + w v_k
    poly = dict(P)
    for k,(lo,hi) in enumerate(box):
        w = hi - lo; new = {}
        for m, v in poly.items():
            e = m[k]
            for jj in range(e+1):
                mm = list(m); mm[k] = jj
                new[tuple(mm)] = new.get(tuple(mm),0) + v*comb(e,jj)*lo**(e-jj)*w**jj
        poly = new
    # tensor coefficient array then convert one axis at a time
    arr = {}
    for J in itertools.product(*(range(d+1) for d in dg)): arr[J] = Fr(0)
    for m, v in poly.items(): arr[m] += v
    for k in range(3):
        d = dg[k]; newarr = {}
        for J in arr:
            s = Fr(0)
            for ii in range(J[k]+1):
                I = list(J); I[k] = ii
                s += arr[tuple(I)] * Fr(comb(J[k],ii), comb(d,ii))
            newarr[J] = s
        arr = newarr
    return arr
cert = json.load(open(CERT))
cc = {tuple(c['cell']): c for c in cert['cells']}
assert len(cc) == 56 and set(cc) == set(itertools.combinations_with_replacement(range(6),3))
# verify bspline_pieces_local in cert against convolution-derived pieces (just informational)
for q, d in cert['bspline_pieces_local'].items():
    for a, co in d.items():
        mine = list(piece(int(q), int(a))) + [Fr(0)]*int(q)
        assert [Fr(x) for x in co] == mine[:int(q)], (q,a)
allok = True; myboxes_total = 0
for a in sorted(cc):
    c = cc[a]
    V = Vcell(a)
    divs = [(i,j) for i in range(3) for j in range(i+1,3) if a[i]==a[j]]
    assert sorted(map(tuple,c['divisors'])) == sorted(divs)
    if not V:
        ok = c['zero'] is True
        print(a, 'V_a == 0', 'cert zero flag agrees:', ok); allok &= ok; continue
    assert c['zero'] is False
    Q = V
    for (i,j) in divs: Q = div_lin(Q, i, j)
    dg = degs(Q)
    # (A) verify certificate boxes: tiling via dyadic refinement + my Bernstein coefficients
    boxes = [[(Fr(lo),Fr(hi)) for lo,hi in b['box']] for b in c['boxes']]
    den = 1
    for b in boxes:
        for lo,hi in b: den = max(den, lo.denominator, hi.denominator)
    cover = {}
    for b in boxes:
        assert all(0 <= lo < hi <= 1 for lo,hi in b)
        rngs = [range(int(lo*den), int(hi*den)) for lo,hi in b]
        for g in itertools.product(*rngs): cover[g] = cover.get(g,0)+1
    tiles = len(cover) == den**3 and all(v == 1 for v in cover.values())
    mins = []
    for b in boxes:
        B = bern(Q, dg, b); mins.append(min(B.values()))
    certok = tiles and all(m >= 0 for m in mins) and dg == c['degrees']
    # (B) my own cover from scratch: uniform bisection of all axes until Bernstein coeffs >= 0
    def mycover(box, depth):
        B = bern(Q, dg, box)
        if min(B.values()) >= 0: return 1
        if depth >= 6: raise RuntimeError(('no cover', a, box))
        tot = 0
        for halves in itertools.product(*[((lo,(lo+hi)/2),((lo+hi)/2,hi)) for lo,hi in box]):
            tot += mycover(list(halves), depth+1)
        return tot
    nb = mycover([(Fr(0),Fr(1))]*3, 0); myboxes_total += nb
    allok &= certok
    print(a, 'deg', dg, 'cert boxes', len(boxes), 'tile', tiles, 'min bern', [str(m) for m in mins], 'cert-ok', certok, '| own cover boxes', nb)
print('ALL C6 OK', allok, 'own boxes', myboxes_total)
