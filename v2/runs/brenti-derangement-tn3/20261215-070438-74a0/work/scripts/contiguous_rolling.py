#!/usr/bin/env python3
"""Memory-light check: keep only a few consecutive rows of d.  Checks every admissible
contiguous 2x2 minor (rows h,h+1; cols j,j+1; 1<=j<=h-1) and 3x3 minor
(rows h..h+2; cols j..j+2; 1<=j<=h-1) with bottom row <= H.  Usage: contiguous_rolling.py H"""
import sys, time
H = int(sys.argv[1])
def nxt(prev, cur, h):   # row h+1 from rows h-1 (prev) and h (cur); rows are lists of length H+3
    n = len(cur); new = [0]*n
    for j in range(1, min(h+2, n)):
        new[j] = j*cur[j] + (h+1-j)*cur[j-1] + h*prev[j-1]
    return new
W = H+3
r0 = [1]+[0]*(W-1); r1 = [0]*W          # rows 0 and 1
rows = {0: r0, 1: r1}
rows[2] = nxt(r1, r1, 1); rows[2][1] = 1*r1[1] + 1*r1[0] + 1*r0[0]  # d(2,1)=1
assert rows[2][:3] == [0, 1, 0]
t = time.time(); c2 = c3 = 0
h = 2
while h + 2 <= H:
    if h+1 not in rows: rows[h+1] = nxt(rows[h-1], rows[h], h)
    if h+2 not in rows: rows[h+2] = nxt(rows[h], rows[h+1], h+1)
    a, b, c = rows[h], rows[h+1], rows[h+2]
    for j in range(1, h):
        assert a[j]*b[j+1] - a[j+1]*b[j] > 0, ("2x2", h, j); c2 += 1
        M = (a[j]*(b[j+1]*c[j+2]-b[j+2]*c[j+1]) - a[j+1]*(b[j]*c[j+2]-b[j+2]*c[j])
             + a[j+2]*(b[j]*c[j+1]-b[j+1]*c[j]))
        assert M > 0, ("3x3", h, j); c3 += 1
    rows.pop(h-1, None)
    h += 1
# last 2x2 rows (H-1, H)
a, b = rows[H-1], rows[H]
for j in range(1, H-1):
    assert a[j]*b[j+1] - a[j+1]*b[j] > 0; c2 += 1
print(f"H={H}: {c2} contiguous 2x2 and {c3} contiguous 3x3 admissible minors, all > 0 ({time.time()-t:.1f}s)")
