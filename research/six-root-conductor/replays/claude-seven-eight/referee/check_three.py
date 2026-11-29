"""All 3-term multisets {1, a, b} in mu_N: those that are shortest and have |PG| >= 4."""
from ref import Cyc, euler_phi
from itertools import combinations_with_replacement, combinations
from collections import Counter
from math import gcd
def nonshort3(T, N):
    for a, b in combinations(T, 2):
        d = (a - b) % N
        if N % 2 == 0 and d == N // 2: return True
        if N % 3 == 0 and d in (N // 3, 2 * N // 3): return True
    ds = sorted(((x - T[0]) % N) for x in T)
    if N % 3 == 0 and ds == [0, N // 3, 2 * N // 3]: return True
    if N % 5 == 0 and all(d % (N // 5) == 0 for d in ds) and len(set(ds)) == 3: return True
    return False
for N in (30, 60, 210, 420, 660, 780):
    F = Cyc(N)
    out = Counter(); inj = True; mx = 0
    for a, b in combinations_with_replacement(range(N), 2):
        X = [0, a, b]
        if nonshort3(X, N): continue
        # cheap float filter before the exact count
        r = F.pg_order(X)
        if r is None: continue
        mx = max(mx, r[0])
        if r[0] >= 4:
            out[r] += 1
            syms = F.proj_syms(X)
            M = r[1]
            # restrict to Gal(Q_M): classes of t mod M; injective on Q(zeta_5)?
            tm = {t % M for t, _ in syms}
            t5 = {t % 5 for t in tm}
            if M % 5 or len(t5) != len(tm): inj = False
    print(N, "max |PG| over shortest 3-term:", mx, " (|PG|, M) with |PG| >= 4:", dict(out), " injective on Q(zeta_5):", inj, flush=True)
