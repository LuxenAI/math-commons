# consistency: rowscan over all a<b<c<=N must reproduce the positive count of the full box scan
import sys, random
from dtab import table_rec
from rowscan import scan_rows
N = int(sys.argv[1])
D = table_rec(N)
tot = neg = zero = 0
for c in range(N+1):
    for b in range(c):
        for a in range(b):
            n, ng, z, best, arg = scan_rows(D, a, b, c)
            tot += n; neg += ng; zero += z
print("N", N, "evaluated", tot, "neg", neg, "nontrivial zero", zero)
# check the support lemma on random pruned minors exactly
random.seed(12345)
bad = 0; checked = 0
def det3(r, cc):
    M = [[D[i][j] for j in cc] for i in r]
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
            + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
while checked < 200000:
    r = sorted(random.sample(range(N+1), 3)); cc = sorted(random.sample(range(N+1), 3))
    a,b,c = r; x,y,z = cc
    inside = (a == 0 and x == 0) or (a >= 1 and 1 <= x <= a-1 and y <= b-1 and z <= c-1)
    if a == 0 and x == 0:
        inside = y <= b-1 and z <= c-1
    if not inside:
        checked += 1
        if det3(r, cc) != 0: bad += 1; print("lemma fails", r, cc)
print("support lemma random check: pruned minors tested", checked, "nonzero found", bad)
