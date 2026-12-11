"""Two successive compressions for one-sided order-20 symmetry at length 275."""
from collections import Counter
from itertools import product

# Pairs represent x + y*omega in the Eisenstein integers.
ROOTS = [(1, 0), (0, 1), (-1, -1)]


def add(*values):
    return tuple(map(sum, zip(*values)))


def scale(k, value):
    x, y = value
    return k*x, k*y


def conjugate(value):
    x, y = value
    return x-y, -y


def norm(value):
    x, y = value
    return x*x - x*y + y*y


def energy(row):
    return sum(map(norm, row))


def trace(row, shift):
    """Twice the real part of the periodic autocorrelation."""
    shifted = row[shift:] + row[:shift]
    return sum(norm(add(a, b)) for a, b in zip(row, shifted)) - 2*energy(row)


def possible_rows(bound):
    # Norm >= 3*x^2/4 and >= 3*y^2/4. The bounds used below never exceed 10.
    return [(x, y) for x, y in product(range(-4, 5), repeat=2)
            if (x+y) % 3 == 2 and norm((x, y)) <= bound]


def first_word():
    for star in (lambda x: x, conjugate):
        for i, j in product(ROOTS[1:], repeat=2):
            centers = [ROOTS[0], i, j, star(j), star(i)]
            if centers.count(ROOTS[1]) != 2:
                continue
            for a, b, c in product(ROOTS, repeat=3):
                if star(a) != a:
                    continue
                outer = [a, b, c, star(c), star(b)]
                special = [add(x, scale(10, y)) for x, y in zip(centers, outer)]
                for r, s in product(possible_rows(4), repeat=2):
                    ordinary = [r, s, star(s), star(r)]
                    e = energy(special) + 5*energy(ordinary)
                    if e > 505:
                        continue
                    collapsed = [add(*special)] + [scale(5, x) for x in ordinary]
                    if add(*collapsed) != (-1, 0):
                        continue
                    variance_b = 2208 - (5*e - energy(collapsed))
                    if 0 <= variance_b <= 5*(530-e):
                        yield e, variance_b, trace(collapsed, 1), trace(collapsed, 2)


def main():
    profiles = Counter(first_word())
    expected = {(475, 24, -80, -110), (475, 24, -110, -80),
                (505, 24, 190, -530), (505, 24, -530, 190)}
    if profiles != Counter({key: 4 for key in expected}):
        raise ValueError(f"unexpected first-word profiles {profiles}")
    print(f"{sum(profiles.values())} descriptions, {len(profiles)} profiles")
    for entries in product(possible_rows(10), repeat=4):
        tail = [scale(5, x) for x in entries]
        residual = add((-1, 0), scale(-1, add(*tail)))
        row = [residual] + tail
        for e, variance_b, t1, t2 in profiles:
            if 5*(530-e) - energy(row) != variance_b:
                continue
            if trace(row, 1) + t1 == -220 and trace(row, 2) + t2 == -220:
                raise ValueError(f"unresolved partner profile {row}")
    print("No partner passes the five-position tests.")


if __name__ == "__main__":
    main()
