"""Non-vacuity controls for my_check.py: the same routines must REJECT known-false inputs.
usage: python3 -I -B neg_check.py   (reads the helper definitions from my_check.py in this directory)"""
import os
from fractions import Fraction as Fr
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'my_check.py')).read()
exec(src.split('# B-spline self-test')[0])
# also pull in the later helper definitions (Sturm, bivariate) without running the checks
for start, end in [('# ---------------------------------------------------------------- Sturm', '# ---------------------------------------------------------------- (A)'),
                   ('# bivariate polys', 'say("== (C) two-variable')]:
    exec(start + src.split(start)[1].split(end)[0])
def M(q, x):
    x = Fr(x)
    if q >= 2 and (x <= 0 or x >= q):
        return Fr(0)
    return pev(piece_tp(q, int(x // 1)), x)

out = []
# 1. ECT must fail at (6,7) (k=6) and (5,6) (k=5); report the failing pieces
for (mu, b) in [(6, 7), (5, 6)]:
    bad = []
    for k in range(1, mu + 1):
        for j in range(b):
            W = pdet([[pder(piece_tp(b + i, j), r) for i in range(k)] for r in range(k)])
            if not pos_open_piece(W, j, j + 1):
                bad.append((k, j, sturm_count_open(W, Fr(j), Fr(j + 1))))
    out.append(f"ECT({mu},{b}) rejected pieces (k, piece, #roots): {bad}")
    assert bad, "control failed: ECT accepted"
# value at the cited points
for (b, k, x) in [(7, 6, Fr(13, 8)), (6, 5, Fr(59, 40))]:
    j = int(x)
    W = pdet([[pder(piece_tp(b + i, j), r) for i in range(k)] for r in range(k)])
    out.append(f"W_{k} for a={b} at {x}: {float(pev(W, x)):.3e}")
    assert pev(W, x) < 0
# 2. known exact negative K_{6,7}
s = [Fr(4, 3), Fr(3, 2), Fr(5, 3), Fr(11, 6), Fr(2), Fr(13, 6)]
rows = [[{(0, 0): M(7 + i, x)} if M(7 + i, x) else {} for x in s] for i in range(6)]
v = bdet(rows).get((0, 0), Fr(0))
out.append(f"K_67 at hunter witness = {float(v):.4e}")
assert v < 0
# 3. bivariate certifier must reject a polynomial negative somewhere in the open box
F = {(1, 0): Fr(1), (0, 1): Fr(-1), (0, 0): Fr(1, 10)}       # x1 - x2 + 1/10 on [0,1]^2: negative near (0,1)
box = ((Fr(0), Fr(1)), (Fr(0), Fr(1)))
r = cert_box(F, box, box, 0, {'boxes': 0})
out.append(f"bivariate certifier on x1-x2+1/10: {r}")
assert r is False
G = {(2, 0): Fr(1), (0, 2): Fr(1), (1, 0): Fr(-1), (0, 1): Fr(-1), (0, 0): Fr(1, 2) - Fr(1, 1000)}   # (x1-1/2)^2+(x2-1/2)^2 - 1/1000
r = cert_box(G, box, box, 0, {'boxes': 0})
out.append(f"bivariate certifier on a small interior dip: {r}")
assert r is False
G2 = {(2, 0): Fr(1), (0, 2): Fr(1), (1, 0): Fr(-1), (0, 1): Fr(-1), (0, 0): Fr(1, 2) + Fr(1, 1000)}
st = {'boxes': 0}
r = cert_box(G2, box, box, 0, st)
out.append(f"bivariate certifier on a positive dip (needs subdivision): {r} ({st['boxes']} boxes)")
assert r is True
# 4. Sturm counter sanity
assert sturm_count_open(pmul([Fr(-3, 2), Fr(1)], pmul([Fr(-3, 2), Fr(1)], [Fr(-1, 3), Fr(1)])), Fr(0), Fr(2)) == 2
out.append("Sturm: (x-3/2)^2 (x-1/3) has 2 distinct roots in (0,2): OK")
for line in out:
    print(line)
print("NEG_CHECK: ALL CONTROLS BEHAVE")
