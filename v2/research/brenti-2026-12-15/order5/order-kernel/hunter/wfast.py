"""Exact sign analysis of the fully confluent kernel (all m points coalescing in one cell)
   W_{m,a,j}(u) = det[ L_{a+i,j}^{(t)}(u)/t! ]_{i,t<m},   L_{q,j}(u) = M_q(j+u), u in [0,1].
If W(u) < 0 for some u in [0,1] then K_{m,a}(s) < 0 for m distinct points s close to j+u
(K = W * Vandermonde + higher-order terms within the cell).
Method: integer evaluation (positive row scalings) at u = 0..deg, exact Newton interpolation,
conversion to Bernstein form on [0,1], adaptive de Casteljau subdivision.  Outcome per cell:
'nonneg' (all Bernstein coefficients >= 0 on every subinterval: a proof that W>=0 on the cell),
'NEG' with an exact rational u and W(u)<0, or 'undecided'.
usage: wfast.py m a_lo a_hi
"""
import sys, json, math
from fractions import Fraction as F
from exact_scan import IntKernel, bareiss

def W_values(m, a, j, deg):
    ker = IntKernel(m, a, 0)  # D = 1
    vals = []
    for x in range(deg + 1):
        A = ker.matrix((j,) * m, [x] * m)
        vals.append(bareiss(A))
    return vals

def newton_to_power(xs, ys):
    n = len(xs)
    coef = [F(y) for y in ys]
    for k in range(1, n):
        for i in range(n - 1, k - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) / (xs[i] - xs[i - k])
    # convert Newton form to power basis
    p = [F(0)] * n
    for k in range(n - 1, -1, -1):
        # p = p*(x - xs[k]) + coef[k]
        newp = [F(0)] * n
        for i in range(n - 1):
            newp[i + 1] += p[i]
        for i in range(n):
            newp[i] -= xs[k] * p[i]
        newp[0] += coef[k]
        p = newp
    return p

def to_bernstein(p):
    n = len(p) - 1
    b = []
    for k in range(n + 1):
        s = F(0)
        for i in range(k + 1):
            s += F(math.comb(k, i), math.comb(n, i)) * p[i]
        b.append(s)
    return b

def split(b):
    # de Casteljau at 1/2
    n = len(b) - 1
    left, right = [b[0]], [b[-1]]
    cur = b[:]
    for r in range(1, n + 1):
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        left.append(cur[0])
        right.append(cur[-1])
    return left, right[::-1]

def evalp(p, x):
    r = F(0)
    for c in reversed(p):
        r = r * x + c
    return r

def analyse(p, maxdepth=30):
    """returns ('nonneg',None) | ('NEG', u) | ('undecided', None)"""
    if all(c == 0 for c in p):
        return 'zero', None
    stack = [(to_bernstein(p), F(0), F(1), 0)]
    undecided = False
    while stack:
        b, lo, hi, d = stack.pop()
        if min(b) >= 0:
            continue
        # endpoint / interior test points
        if b[0] < 0:
            return 'NEG', lo
        if b[-1] < 0:
            return 'NEG', hi
        mid = (lo + hi) / 2
        if evalp(p, mid) < 0:
            return 'NEG', mid
        if d >= maxdepth:
            undecided = True
            continue
        l, r = split(b)
        stack.append((l, lo, mid, d + 1))
        stack.append((r, mid, hi, d + 1))
    return ('undecided', None) if undecided else ('nonneg', None)

def Wpoly(m, a, j):
    deg = m * (a - 1)
    deg = max(deg, 0) + 1
    xs = list(range(deg + 1))
    ys = W_values(m, a, j, deg)
    p = newton_to_power([F(x) for x in xs], ys)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

if __name__ == '__main__':
    m, alo, ahi = map(int, sys.argv[1:4])
    for a in range(alo, ahi + 1):
        res = []
        for j in range(0, a + m - 1):
            p = Wpoly(m, a, j)
            st, u = analyse(p)
            if st == 'NEG':
                # normalised size at the point (Wronskian / column norms), via the exact matrix
                res.append({'cell': j, 'status': st, 'u': str(u), 'x': str(j + u)})
            elif st == 'undecided':
                res.append({'cell': j, 'status': st})
        neg = [r for r in res if r['status'] == 'NEG']
        und = [r for r in res if r['status'] == 'undecided']
        print(json.dumps({'m': m, 'a': a, 'n_cells': a + m - 1, 'NEG': neg, 'undecided': und}), flush=True)
