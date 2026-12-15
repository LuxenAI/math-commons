#!/usr/bin/env python3
"""Compute d(h,j) by the recurrence and check positivity of all admissible contiguous
2x2 and 3x3 minors with bottom row <= H.  Usage: contiguous.py H [certfile]"""
import sys, json, time
H = int(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else None
# d[h][j] for 0<=h<=H, 0<=j<=H
d = [[0]*(H+2) for _ in range(H+1)]
d[0][0] = 1
for h in range(1, H):
    for j in range(1, h+2):
        d[h+1][j] = j*d[h][j] + (h+1-j)*d[h][j-1] + h*d[h-1][j-1]
# sanity: row sums are derangement numbers, positivity pattern
D = [1, 0]
for n in range(1, H): D.append(n*(D[n]+D[n-1]))
for h in range(H+1):
    assert sum(d[h]) == D[h]
    for j in range(H+2):
        assert (d[h][j] > 0) == ((h, j) == (0, 0) or (h >= 2 and 1 <= j <= h-1))
def m2(h, j):
    return d[h][j]*d[h+1][j+1] - d[h][j+1]*d[h+1][j]
def m3(h, j):
    a = [[d[h+r][j+c] for c in range(3)] for r in range(3)]
    return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1]) - a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])
            + a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
t = time.time()
c2 = c3 = 0
two, three = [], []
for h in range(2, H):          # rows h,h+1 <= H
    for j in range(1, h):      # admissible: 1<=j<=h-1
        v = m2(h, j); assert v > 0, (h, j); c2 += 1
        if out: two.append([h, j, str(v)])
for h in range(2, H-1):        # rows h,h+1,h+2 <= H
    for j in range(1, h):
        v = m3(h, j); assert v > 0, (h, j); c3 += 1
        if out: three.append([h, j, str(v)])
print(f"H={H}: {c2} contiguous 2x2 and {c3} contiguous 3x3 admissible minors, all > 0 ({time.time()-t:.1f}s)")
if out:
    json.dump({"H": H,
               "table": [[str(d[h][j]) for j in range(h+1)] for h in range(H+1)],
               "minors2": two, "minors3": three}, open(out, "w"))
