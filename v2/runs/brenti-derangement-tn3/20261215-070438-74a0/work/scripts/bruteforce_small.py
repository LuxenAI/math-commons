#!/usr/bin/env python3
"""Directly check MC.Claim's minor3 >= 0 for all rows a<b<c<=R and columns x<y<z<=R
(columns > R-1 only add zero columns for rows <= R, so they need no separate check
beyond z <= R).  Usage: bruteforce_small.py R"""
import sys, itertools
R = int(sys.argv[1])
d = [[0]*(R+2) for _ in range(R+1)]; d[0][0] = 1
for h in range(1, R):
    for j in range(1, R+1):
        d[h+1][j] = j*d[h][j] + (h+1-j)*d[h][j-1] + h*d[h-1][j-1]
cnt = 0; zero = 0
rows = list(itertools.combinations(range(R+1), 3)); cols = rows
for a, b, c in rows:
    for x, y, z in cols:
        v = (d[a][x]*(d[b][y]*d[c][z]-d[b][z]*d[c][y]) - d[a][y]*(d[b][x]*d[c][z]-d[b][z]*d[c][x])
             + d[a][z]*(d[b][x]*d[c][y]-d[b][y]*d[c][x]))
        assert v >= 0, (a, b, c, x, y, z, v)
        cnt += 1; zero += (v == 0)
print(f"R={R}: checked {cnt} minors (rows,cols in 0..{R}); all >= 0; {zero} are zero")
