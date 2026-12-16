"""Eulerian triangle E(n,k) from the descent recurrence of the problem statement (exact ints)."""
def eulerian_rows(N):
    E = [[1]]
    for n in range(1, N + 1):
        p = E[-1]
        row = [0] * (n + 1)
        for k in range(n + 1):
            a = (k + 1) * p[k] if k < n else 0          # E(n-1,k)=0 for k>n-1
            b = (n - k + 1) * p[k - 1] if k > 0 else 0  # E(n-1,-1)=0
            row[k] = a + b
        E.append(row)
    return E

def ent(E, n, k):
    return E[n][k] if k <= n else 0
