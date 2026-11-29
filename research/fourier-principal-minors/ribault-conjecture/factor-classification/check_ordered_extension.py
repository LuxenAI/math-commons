"""Check an ordered-square permutation witness at M=4, N=2 over Z[i]."""

from itertools import combinations, permutations, product


I_POWERS = ((1, 0), (0, 1), (-1, 0), (0, -1))
POINTS = range(4)
INCREASING_IMAGES = {
    (0, 1): (1, 2), (0, 2): (3, 1), (0, 3): (2, 3),
    (1, 2): (1, 0), (1, 3): (0, 2), (2, 3): (3, 0),
}


def pullback_point(a, b):
    if a == b:
        return a, b
    if a < b:
        return INCREASING_IMAGES[(a, b)]
    return INCREASING_IMAGES[(b, a)][::-1]


def alternant(a, b, e, f):
    x, y = I_POWERS[(a * e + b * f) % 4]
    u, v = I_POWERS[(a * f + b * e) % 4]
    return x - u, y - v


def main():
    det_re = det_im = 0
    for perm in permutations(POINTS):
        sign = (-1) ** sum(perm[a] > perm[b] for a, b in combinations(POINTS, 2))
        re, im = I_POWERS[sum(a * e for a, e in enumerate(perm)) % 4]
        det_re += sign * re
        det_im += sign * im
    assert (det_re, det_im) == (0, -16)
    # Conjugating and dividing by 4^(4-2) gives i.
    pairs = list(product(POINTS, repeat=2))
    assert {pullback_point(*ab) for ab in pairs} == set(pairs)
    checks = 0
    for a, b in pairs:
        A, B = pullback_point(a, b)
        for e, f in combinations(POINTS, 2):
            complement = [j for j in POINTS if j not in (e, f)]
            x, y = alternant(a, b, *complement)
            sign = (-1) ** (e + f)
            rhs = -sign * y, sign * x  # i * sign * (x+iy)
            assert alternant(A, B, e, f) == rhs, ((a, b), (e, f))
            checks += 1
    print(f"det(F4) = -16i; bijection on 16 ordered pairs;"
          f" {checks} exact Gaussian-integer basis equalities passed.")


if __name__ == "__main__":
    main()
