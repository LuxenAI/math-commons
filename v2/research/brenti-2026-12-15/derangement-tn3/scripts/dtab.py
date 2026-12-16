"""Exact table of d(h,j): derangements of [h] with j excedances.
Method A: the stated recurrence.
Method B: inclusion-exclusion over fixed points with Eulerian (excedance) numbers:
   d_n(t) = sum_k (-1)^{n-k} C(n,k) A_k(t),  A_k(t)=sum_{sigma in S_k} t^{exc sigma}
   with A(n,j) = (j+1) A(n-1,j) + (n-j) A(n-1,j-1), A(0,0)=1.
Method C (small h): brute-force enumeration of permutations.
"""
from math import comb
from itertools import permutations

def table_rec(H):
    d = [[0]*(H+2) for _ in range(H+1)]
    d[0][0] = 1
    # d(1,j)=0
    for h in range(1, H):
        for j in range(0, H+1):
            v = j*d[h][j]
            if j >= 1:
                v += (h+1-j)*d[h][j-1] + h*d[h-1][j-1]
            d[h+1][j] = v
    return [row[:H+1] for row in d]

def table_euler(H):
    A = [[0]*(H+2) for _ in range(H+1)]
    A[0][0] = 1
    for n in range(1, H+1):
        for j in range(0, n):
            A[n][j] = (j+1)*A[n-1][j] + ((n-j)*A[n-1][j-1] if j >= 1 else 0)
    d = [[0]*(H+1) for _ in range(H+1)]
    for n in range(H+1):
        for j in range(H+1):
            s = 0
            for k in range(n+1):
                if j <= k:
                    s += (-1)**(n-k) * comb(n, k) * A[k][j]
            d[n][j] = s
    return d

def table_brute(H):
    d = [[0]*(H+1) for _ in range(H+1)]
    for n in range(H+1):
        for p in permutations(range(n)):
            if any(p[i] == i for i in range(n)):
                continue
            e = sum(1 for i in range(n) if p[i] > i)
            d[n][e] += 1
    return d

if __name__ == "__main__":
    import sys
    H = int(sys.argv[1]) if len(sys.argv) > 1 else 160
    A = table_rec(H)
    B = table_euler(H)
    assert A == B, "recurrence vs Eulerian inclusion-exclusion mismatch"
    C = table_brute(9)
    for n in range(10):
        assert A[n][:10] == C[n][:10], n
    for h in range(6):
        print(h, A[h][:h+1])
    # symmetry and support
    for h in range(2, H+1):
        assert A[h][0] == 0 and all(A[h][j] == 0 for j in range(h, H+1))
        assert all(A[h][j] == A[h][h-j] for j in range(1, h))
        assert all(A[h][j] > 0 for j in range(1, h))
    print("ok: recurrence == Eulerian incl-excl for h<=%d; == brute force for h<=9; symmetric; support 1..h-1" % H)
