"""Numerical evidence (mpmath, high precision; NOT a proof): min over a grid of x in (0,a) of the
normalised nested Wronskians  W_j(x) / prod_i M_{a+i}(x),  j=1..m, for several a.
M_q^{(r)}(x) = sum_t (-1)^t C(r,t) M_{q-r}(x-t)  (derivative formula)."""
import sys
import mpmath as mp
mp.mp.dps = int(sys.argv[3]) if len(sys.argv) > 3 else 80
def Mvals(q, x):
    # returns dict r-> list of M_r(x - t), t=0..q-1 via recurrence, for r=1..q
    vals = [mp.mpf(1) if 0 <= x - t < 1 else mp.mpf(0) for t in range(q)]
    table = {1: vals}
    for r in range(2, q + 1):
        new = [((x - t) * vals[t] + (r - (x - t)) * vals[t + 1]) / (r - 1) for t in range(q - r + 1)]
        vals = new; table[r] = vals
    return table
def W(m, a, x, j):
    tab = Mvals(a + m - 1, x)
    rows = []
    for i in range(j):
        q = a + i
        row = []
        for r in range(j):
            s = mp.mpf(0)
            for t in range(r + 1):
                s += (-1) ** t * mp.binomial(r, t) * tab[q - r][t]
            row.append(s)
        rows.append(row)
    return mp.det(mp.matrix(rows))
m = int(sys.argv[1])
alist = [int(v) for v in sys.argv[2].split(',')]
for a in alist:
    worst = {}
    N = 240
    xs = [mp.mpf(a) * k / N for k in range(1, N)] + [mp.mpf(a) - mp.mpf(1) / 2 ** e for e in range(1, 8)] + [mp.mpf(1) / 2 ** e for e in range(1, 8)]
    for x in xs:
        tab = Mvals(a + m - 1, x)
        P = 1
        for j in range(1, m + 1):
            w = W(m, a, x, j)
            if j not in worst or w < worst[j][0]:
                worst[j] = (w, x)
    print(f"m={m} a={a}: min_x W_j sign/value: " + "; ".join(f"j={j}:{mp.nstr(worst[j][0],3)}@{mp.nstr(worst[j][1],4)}" for j in sorted(worst)), flush=True)
