"""Lemma Q with 4 | M (outside the proof as written): shortest X in mu_N with full PG and n < phi(M)?"""
from drive import *
from itertools import combinations_with_replacement
from collections import Counter
for N, nmax in ((8, 3), (12, 3), (16, 5), (20, 5), (24, 5), (28, 5), (40, 4), (60, 4), (56, 4), (84, 4)):
    full = Counter(); viol = []
    for n in range(1, nmax + 1):
        for rest in combinations_with_replacement(range(N), n - 1):
            X = [0] + list(rest)
            M = ratio_conductor(N, X)
            if M % 4:
                continue
            r = exact_pg(N, X)
            if r is None:
                continue
            pg, M = r
            if pg == euler_phi(M):
                sh, _ = shortness(N, X)
                if sh == "short":
                    full[(n, M)] += 1
                    if n < euler_phi(M):
                        viol.append(X)
    print(N, "shortest with 4 | M and full PG, by (n, M):", dict(sorted(full.items())), "violations of n >= phi(M):", viol[:5], flush=True)
