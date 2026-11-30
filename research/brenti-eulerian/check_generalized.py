"""Verify generalized Worpitzky identities and small quadratic cutoffs over the rationals."""
from fractions import Fraction
from itertools import combinations
if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def rising_binomial(mass, index):
    result = Fraction(1)
    for j in range(index):
        result *= (mass + j) / Fraction(j + 1)
    return result


def rows(b, d, final_time, width):
    row = [Fraction(1)] + [Fraction(0)] * (width - 1)
    yield row
    for u in range(final_time):
        row = [(d + i) * row[i] + ((u + 1 - i + b) * row[i-1] if i else 0)
               for i in range(width)]
        yield row


def determinant(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1)**i * value * determinant([r[:i]+r[i+1:] for r in matrix[1:]])
               for i, value in enumerate(matrix[0]))


checked = 0
for b, d in [(1,1),(2,1),(1,2),(3,5),(Fraction(1,3),Fraction(1,4)),(Fraction(1,2),Fraction(3,2))]:
    B = b + d
    for u, row in enumerate(rows(b, d, 20, 9)):
        for j in range(9):
            left = rising_binomial(B, j) * (d+j)**u
            right = sum(rising_binomial(u+B, j-i)*row[i] for i in range(j+1))
            assert left == right
            if j:
                assert 0 <= left-row[j] <= max(u+B,1)*rising_binomial(B,j-1)*(d+j-1)**u
            checked += 1
print("exact generalized Worpitzky checks", checked)

checked_minors = 0
for b,d,K in [(1,1,3), (2,1,3), (1,2,3), (2,3,4)]:
    T = 8*(K+b+d)**2
    block = list(rows(b,d,T+K,K))[T:]
    for size in range(1,K+1):
        for J in combinations(range(K),size):
            dets = [determinant([[block[a+i][j] for j in J] for i in range(size)]) for a in (0,1)]
            assert min(dets) > 0
            if d == 1 and J == (0,):
                assert dets[1] == dets[0]
            else:
                assert dets[1] > dets[0]
            checked_minors += 1
print("exact shifted determinant pairs at quadratic cutoff",checked_minors)
