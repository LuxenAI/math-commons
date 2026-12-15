"""Neville elimination of the leading (N+1)x(N+1) block of the Eulerian triangle.
Writes cert/neville_N{N}.json and checks the result reaches the identity."""
import sys, json
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from eulerian import eulerian_rows, ent
N = int(sys.argv[1]); out = sys.argv[2]
E = eulerian_rows(N)
A = [[Fr(ent(E, n, k)) for k in range(N + 1)] for n in range(N + 1)]
steps = []
for k in range(N):
    for i in range(N, k, -1):
        m = A[i][k] / A[i - 1][k]
        steps.append([i, k, f"{m.numerator}/{m.denominator}"])
        for j in range(N + 1):
            A[i][j] -= m * A[i - 1][j]
assert all(A[i][j] == (1 if i == j else 0) for i in range(N + 1) for j in range(N + 1))
json.dump({"N": N, "steps": steps}, open(out, "w"))
print("wrote", out, len(steps), "steps")
