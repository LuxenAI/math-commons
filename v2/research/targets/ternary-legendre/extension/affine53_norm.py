"""Exact controls for the order-four affine-copy restriction at length 53.

Run python3 -IB affine53_norm.py. The enumeration here covers 4096 signs,
independent of the phase-denominator search. The cosine grid is certified
by signs of an integer polynomial in reflect.py.
"""

from itertools import product
from pathlib import Path
from runpy import run_path
from unittest import TestCase, main

P = 53
SCALE = 256
GEN = 2
U = 23


def order(n):
    return next(j for j in range(1, P) if pow(n, j, P) == 1)


def parameters():
    path = Path(__file__).resolve().with_name("reflect.py")
    p, g, *c = map(int, run_path(str(path))["parameters"](P).split())
    if p != P or g != GEN or len(c) != P:
        raise ValueError("incorrect cosine grid")
    return c


def matrix():
    c = parameters()
    reps = [pow(GEN, i, P) for i in range(13)]
    return [[c[k*j % P] - c[k*U*j % P] for j in reps] for k in reps]


def passes(d, grid):
    # |each weight error| < 1/SCALE by the two half-unit bounds.
    err = sum(map(abs, d))
    for row in grid:
        z = abs(sum(x*y for x, y in zip(row, d)))
        if z-err >= 18*SCALE:
            return False
    return True


def signs(grid):
    return [d for tail in product((-2, 2), repeat=12)
            if passes(d := (2,)+tail, grid)]


def cat(n):
    """The parity convolution operator of the nonzero squares."""
    squares = {i*i % P for i in range(1, P)}
    return [sum(n[(j-i) % P] for i in squares) % 2 for j in range(P)]


def cubic(e):
    """Return the forced F and J in the cyclic binary ring, as coefficient lists."""
    if len(e) != P or any(x not in (0, 1) for x in e):
        raise ValueError("expected a binary length-53 list")
    squares = {i*i % P for i in range(1, P)}
    counts = [sum(e[(j-i) % P] for i in squares) for j in range(P)]
    f = [x % 2 for x in counts]
    h = [x//2 % 2 for x in counts]
    j = [sum((e[(s+i) % P]^h[(s+i) % P])*e[i] for i in range(P)) % 2
         for s in range(P)]
    return f, j


def subfield(j):
    return len(set(j)) > 1 and all(j[s] == j[(U*s) % P] for s in range(P))


class AffineNormControls(TestCase):
    def test_parseval_and_orders(self):
        self.assertEqual((13*18**2-1)//53, 79)
        self.assertEqual(U*U % P, P-1)
        self.assertEqual(order(GEN), 52)
        self.assertEqual([(q, order(q)) for q in (2, 3, 5, 7, 11, 13, 17, 271)],
                         [(2, 52), (3, 52), (5, 52), (7, 26), (11, 26),
                          (13, 13), (17, 26), (271, 26)])
        self.assertEqual(324-53*2**2, 2**4*7)

    def test_small_degree_thirteen_residues(self):
        for q, expected in [(7, [-5, -2, 2, 5]), (11, [-6, -5, 5, 6]),
                            (13, [-8, -5, 5, 8])]:
            self.assertEqual([d for d in range(-8, 9) if (53*d*d-324) % q == 0],
                             expected)
        self.assertGreater(13*25, 79)
        self.assertLessEqual(12*4+25, 79)
        self.assertGreater(11*4+2*25, 79)

    def test_single_change_at_seven(self):
        c = parameters()
        # At frequency three the sign is negative and e_3-e_16 > 1.
        self.assertEqual(pow(3, 26, P), P-1)
        chi = lambda i: 1 if pow(i, 26, P) == 1 else -1
        self.assertGreater(2*sum(chi(i)*c[i] for i in range(1, 27)), 26)
        self.assertGreater(c[3]-c[(3*U) % P]-1, SCALE)
        # 2*sqrt(53) + 7 > 18, without a square-root approximation.
        self.assertGreater(4*53, (18-7)**2)
        self.assertFalse(passes(tuple((-5 if i == 0 else 2*(-1)**i)
                                      for i in range(13)), matrix()))

    def test_four_divides_energy(self):
        g = matrix()
        expected = tuple(2*(-1)**i for i in range(13))
        self.assertEqual(signs(g), [expected])
        self.assertTrue(passes(tuple(-x for x in expected), g))
        self.assertFalse(passes((2,)*13, g))

    def test_paley_identities(self):
        delta = [1]+[0]*(P-1)
        residues = cat(delta)
        self.assertEqual(sum(residues), 26)
        self.assertEqual(cat(residues),
                         [x^y^1 for x, y in zip(residues, delta)])
        self.assertEqual(cat([1]*P), [0]*P)


    def test_cubic_control(self):
        # F passes the first binary test. The lifted subfield test rejects it.
        support = {0, 1, 8, 10, 11, 14, 22, 34, 35, 36, 38, 41, 42, 45, 47, 48, 52}
        e = [int(i in support) for i in range(P)]
        f, j = cubic(e)
        self.assertEqual((sum(e), sum(f), sum(x*y for x, y in zip(e, f))), (17, 18, 0))
        self.assertEqual(f, cat(e))
        self.assertNotEqual(j[1], j[23])
        self.assertFalse(subfield(j))
        delta = [1]+[0]*(P-1)
        self.assertEqual(cubic(delta), (cat(delta), delta))
        self.assertTrue(subfield(delta))
        self.assertFalse(subfield([1]*P))


if __name__ == "__main__":
    main(verbosity=2)
