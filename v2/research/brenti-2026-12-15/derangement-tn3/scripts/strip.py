"""Edge strips far out. The recurrence for d(h+1,j) only uses columns j and j-1, so the left strip
d(h,j), 0<=j<=J, can be computed for very large h; the right edge follows from the symmetry
d(h,j)=d(h,h-j) (h>=2; checked in dtab.py up to h=160 and re-checked here against the full table
for h<=200).
Tests (exact ints):
 (L) all row triples a<b<c<=RL with all column triples x<y<z<=JL (left strip);
 (N) near rows far out: a in AS, a<b<c<=a+G, columns from S={1..K} U {a-K..c-1}, every column triple.
Usage: strip.py OUT.json"""
import sys, json, time
from itertools import combinations
from dtab import table_rec
J = 24; HMAX = 2100
t0 = time.time()
S = [[0]*(J+1) for _ in range(HMAX+1)]
S[0][0] = 1
for h in range(1, HMAX):
    for j in range(0, J+1):
        v = j*S[h][j]
        if j >= 1:
            v += (h+1-j)*S[h][j-1] + h*S[h-1][j-1]
        S[h+1][j] = v
F = table_rec(200)
for h in range(201):
    assert S[h][:min(J, h)+1] == F[h][:min(J, h)+1]
def d(h, j):
    if h == 0: return 1 if j == 0 else 0
    if j <= 0 or j >= h: return 0
    if j <= J: return S[h][j]
    if h - j <= J: return S[h][h-j]
    raise KeyError((h, j))
def det3(r, cc):
    M = [[d(i, j) for j in cc] for i in r]
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
            + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0])), M
def perm3(M):
    return (M[0][0]*(M[1][1]*M[2][2]+M[1][2]*M[2][1]) + M[0][1]*(M[1][0]*M[2][2]+M[1][2]*M[2][0])
            + M[0][2]*(M[1][0]*M[2][1]+M[1][1]*M[2][0]))
out = sys.argv[1]
res = {}
# (L) left strip, all row triples up to RL
RL, JL = 220, 8
cnt = neg = nz = 0; best = (2.0, None); negs = []
for c in range(2, RL+1):
    rc = S[c]
    for b in range(2, c):
        rb = S[b]
        for y, z in combinations(range(1, JL+1), 2):
            m1 = rb[y]*rc[z]-rb[z]*rc[y]
            for a in range(2, b):
                ra = S[a]
                m2 = ra[y]*rc[z]-ra[z]*rc[y]; m3 = ra[y]*rb[z]-ra[z]*rb[y]
                for x in range(1, y):
                    cnt += 1
                    v = ra[x]*m1 - rb[x]*m2 + rc[x]*m3
                    if v < 0:
                        neg += 1; negs.append([[a, b, c], [x, y, z], str(v)])
res["L"] = dict(rows="all 2<=a<b<c<=%d" % RL, cols="all 1<=x<y<z<=%d" % JL, evaluated=cnt, negative=neg,
                negatives=negs[:20], seconds=round(time.time()-t0, 1))
print("L", res["L"], flush=True)
# (N) near rows far out
cnt = neg = nz = 0; best = (2.0, None); negs = []
AS = list(range(30, 401)) + [500, 600, 750, 1000, 1250, 1500, 1750, 2000]
for a in AS:
    G = 5 if a <= 400 else 8
    K = 8 if a <= 400 else 12
    for b in range(a+1, a+G+1):
        for c in range(b+1, a+G+1):
            cols = sorted(set(range(1, K+1)) | set(range(a-K, c)))
            for cc in combinations(cols, 3):
                v, M = det3((a, b, c), cc)
                cnt += 1
                if v < 0:
                    neg += 1; negs.append([[a, b, c], list(cc), str(v)])
                elif v == 0:
                    if perm3(M) > 0: nz += 1
                else:
                    r = v / perm3(M)
                    if r < best[0]: best = (r, [[a, b, c], list(cc)])
res["N"] = dict(rows="a in 30..400 (b,c<=a+5) and a in {500,...,2000} (b,c<=a+8)",
                cols="all triples from {1..K} U {a-K..c-1}, K=8 (a<=400) or 12", evaluated=cnt, negative=neg,
                nontrivial_zero=nz, min_rel=best, negatives=negs[:20], seconds=round(time.time()-t0, 1))
print("N", res["N"], flush=True)
json.dump(res, open(out, "w"))
