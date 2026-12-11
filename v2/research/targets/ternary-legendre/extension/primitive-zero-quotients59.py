"""Enumerate normalized two-alignment CRT quotients over GF(4) at period 59."""
from collections import Counter
from functools import reduce
from operator import xor


P = 59
# 0, 1, w, w+1 in the basis 1,w with w^2 = w+1.
MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
SQUARES = {j*j % P for j in range(1, P)}
E = bytes(1 if j == 0 else 2 if j in SQUARES else 3 for j in range(P))
F = bytes(MUL[t][t] for t in E)
J = bytes([1]*P)
ONE = bytes([1] + [0]*(P-1))
ZERO = bytes(P)


def add(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def monomial(a, phase, shift):
    return bytes(MUL[phase][a[(j-shift) % P]] for j in range(P))


def multiply(a, b):
    result = bytearray(P)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                result[(i+j) % P] ^= MUL[x][y]
    return bytes(result)


def dagger(a):
    return bytes(MUL[a[-j]][a[-j]] for j in range(P))


def histogram(a):
    return tuple(a.count(i) for i in range(4))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_palette(t, x_at_one, y):
    """Compare the pre-phase support test to composition after actual multiplication."""
    h = histogram(t)
    missing = [k for k in (1, 2, 3) if h[k] == 0]
    possible = h[0] == 19 and sorted(h[1:]) == [0, 20, 20]
    observed = [v for v, word in y.items() if
                histogram(word)[0] == 0 and sorted(histogram(word)[1:]) == [19, 20, 20]]
    predicted = [v for v in (1, 2, 3) if possible and MUL[v][x_at_one] == missing[0]]
    require(predicted == observed, "deficient-letter test")


def main():
    for e in (E, F, J):
        require(multiply(e, e) == e and dagger(e) == e, "projector")
    require(add(add(E, F), J) == ONE, "partition of unity")
    for a, b in ((E, F), (E, J), (F, J)):
        require(multiply(a, b) == ZERO, "orthogonality")
    # A full-composition input for the principal-phase control, including the
    # identity quotient as a guaranteed positive composition test.
    x = bytes([1]*19 + [2]*20 + [3]*20)
    x_at_one = reduce(xor, x, 0)
    require(x_at_one != 0 and all(multiply(e, x) != ZERO for e in (E, F)), "unit control")
    weights = Counter()
    profiles = {}
    quotients = set()
    for d in range(P):
        for u in (1, 2, 3):
            second = monomial(F, u, d)
            t = add(E, second)
            if d in (0, 1, 2):
                profiles[d, u] = histogram(t)
            representative = 0 if d == 0 else 1 if d in SQUARES else 2
            # 1 and 2 are enumerated before any other member of their orbit.
            require(histogram(t) == profiles[representative, u], "dilation profile")
            outputs = {}
            for v in (1, 2, 3):
                q = add(t, monomial(J, v, 0))
                outputs[v] = multiply(q, x)
                if (u, d) == (1, 0):
                    continue
                require(q not in quotients, "duplicate quotient")
                quotients.add(q)
                require(multiply(q, E) == E and multiply(q, F) == second, "primitive pieces")
                require(reduce(xor, q, 0) == v and multiply(q, dagger(q)) == ONE, "unitarity")
                cube = multiply(multiply(q, q), q)
                expected = add(add(E, monomial(F, 1, 3*d)), J)
                require(cube == expected and cube.count(0) == (58 if d == 0 else 28), "cube")
                weights[P-q.count(0)] += 1
            check_palette(multiply(t, x), x_at_one, outputs)
    require(weights == {29: 2, 31: 58, 43: 116, 45: 232, 57: 58, 59: 62}, "weight census")
    for (d, u), h in sorted(profiles.items()):
        if (u, d) != (1, 0):
            print("shift", d, "phase", u, "pre-phase coefficients", *h)
    print(len(quotients), "distinct quotients; weights and multiplicities", sorted(weights.items()))


if __name__ == "__main__":
    main()
