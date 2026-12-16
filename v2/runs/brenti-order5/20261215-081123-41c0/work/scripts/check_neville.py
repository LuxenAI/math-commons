"""Independent check of cert/neville_N*.json: apply the steps, verify multipliers >= 0
and that the final matrix is the identity."""
import sys, json
from fractions import Fraction as Fr
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from eulerian import eulerian_rows, ent
d = json.load(open(sys.argv[1])); N = d["N"]
E = eulerian_rows(N)
A = [[Fr(ent(E, n, k)) for k in range(N + 1)] for n in range(N + 1)]
for i, k, s in d["steps"]:
    m = Fr(s)
    assert m >= 0 and 1 <= i <= N
    for j in range(N + 1):
        A[i][j] -= m * A[i - 1][j]
assert all(A[i][j] == (1 if i == j else 0) for i in range(N + 1) for j in range(N + 1))
print("OK: E[0..%d,0..%d] = product of %d elementary bidiagonal factors I+m*e_{i,i-1}, m>=0" % (N, N, len(d["steps"])))
