"""Length-53 controls for the two-length phase recovery code."""
from phase import phase, verify


def controls():
    """Compare with known rational phases by direct cyclic multiplication."""
    P = 53
    # Each positive term is the valuation of f_n = 1-X+X^n at a root.
    examples = {
        3: [(2965351, 12)],
        4: [(58302757, 47)],
        5: [(107, 4), (107, 48), (7103, 21)],
        15: [(5407, 5), (6043, 19)],
    }

    def multiply(f, g):
        return [sum(x*g[(s-j) % P] for j, x in enumerate(f)) for s in range(P)]

    def test(factors):
        terms = []
        f = [1] + [0]*(P-1)
        for n, u, power in factors:
            g = [0]*P
            g[0], g[u], g[n*u % P] = 1, -1, 1
            if power < 0:
                g = g[:1] + g[:0:-1]
            for _ in range(abs(power)):
                f = multiply(f, g)
            for q, index in examples[n]:
                j = index * pow(u, -1, P) % P
                terms.append((q, min(j, P-j), power if j <= P//2 else -power))
        out = phase(tuple(terms))
        if out is None:
            raise ArithmeticError(f"failed phase control {factors}")
        h, b = out
        # Compare b * conjugate(f) with a shift of h*f. Sums agree, so
        # the equality is literal in the group ring, with no Phi adjustment.
        actual = multiply(b, f[:1] + f[:0:-1])
        expected = [h*x for x in f]
        if not any(actual == expected[i:]+expected[:i] for i in range(P)):
            raise ArithmeticError(f"wrong phase orientation {factors}")
        if not verify(terms, h, b):
            raise ArithmeticError("certificate check failed")
        bad = b[:]
        bad[1] += 1
        bad[2] -= 1
        if verify(terms, h, bad):
            raise ArithmeticError("accepted a corrupted phase")

    for n in examples:
        for u in range(1, P):
            test([(n, u, 1)])
    for factors in (
        [(3, 1, 3)], [(3, 2, -4)], [(3, 1, 1), (3, 1, 1)],
        [(3, 1, 1), (3, 1, -1)], [(3, 1, 2), (3, 2, -1)],
        [(3, 1, 1), (4, 3, 2), (5, 9, -1)],
        [(5, 1, 2), (5, 27, -1), (15, 52, 3)],
        [(5, 1, 3), (3, 2, -2), (15, 2, 1)],
    ):
        test(factors)


if __name__ == "__main__":
    controls()
    print("208 decimations, eight product controls and corrupted phases checked")
