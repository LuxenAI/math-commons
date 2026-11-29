"""Referee attack battery: X = (high-symmetry core) + (arbitrary free roots of mu_N), exhaustive.
Each line of JOBS: tag, N, core exponents given in mu_base (scaled to mu_N), base, nfree, bound."""
from drive import *
import sys

Y140 = ([5, 7, 45, 63, 125], 140)                     # five-term maximizer, |PG| = 12
D4 = ([7, 6, 12, 24], 42)                             # zeta_6 + zeta_7 + zeta_7^2 + zeta_7^4, |PG| = 6
D3 = ([5, 6, 24], 30)                                 # zeta_6 + zeta_5 + zeta_5^4, |PG| = 4
D6 = ([11, 6, 18, 24, 30, 54], 66)                    # zeta_6 + sum_QR zeta_11^r, |PG| = 10
P11 = ([1, 3, 4, 5, 9], 11)
P7 = ([1, 2, 4], 7)
P13 = ([1, 3, 4, 9, 10, 12], 13)
T13 = ([1, 3, 9], 13)
M420 = ([175, 189, 21, 60, 120, 240], 420)            # i(z6 + z5 + z5^4) + z7 + z7^2 + z7^4, |PG| = 12
W7 = ([55, 77, 495, 693, 1375, 140, 1400], 1540)      # seven-term witness
ONE = ([0], 1)

JOBS = {
    # n = 7
    "7_all140": (140, ONE, 6, 24),
    "7_y_2free_60060": (60060, Y140, 2, 24),
    "7_y_2free_27720": (27720, Y140, 2, 24),
    "7_D4_3free_4620": (4620, D4, 3, 24),
    "7_D4_3free_5460": (5460, D4, 3, 24),
    "7_D6_1free_120120": (120120, D6, 1, 24),
    "7_M420_1free_120120": (120120, M420, 1, 24),
    "7_P11_2free_4620": (4620, P11, 2, 24),
    "7_P13_1free_60060": (60060, P13, 1, 24),
    "7_D3_4free_420": (420, D3, 4, 24),
    "7_all210": (210, ONE, 6, 24),
    # n = 8
    "8_D4_4free_420": (420, D4, 4, 36),
    "8_D6_2free_4620": (4620, D6, 2, 36),
    "8_D6_2free_60060": (60060, D6, 2, 36),
    "8_M420_2free_4620": (4620, M420, 2, 36),
    "8_M420_2free_5460": (5460, M420, 2, 36),
    "8_W7_1free_60060": (60060, W7, 1, 36),
    "8_P11_3free_4620": (4620, P11, 3, 36),
    "8_P11_3free_1320": (1320, P11, 3, 36),
    "8_P13_2free_5460": (5460, P13, 2, 36),
    "8_T13_y_0": (1820, ([65, 91, 585, 819, 1625, 140, 420, 1260], 1820), 0, 35),
    "8_y_3free_3640": (3640, Y140, 3, 36),
    "8_y_3free_2520": (2520, Y140, 3, 36),
    "8_y_3free_9240": (9240, Y140, 3, 36),
    "8_P7_5free_420": (420, P7, 5, 36),
    "8_D3_5free_210": (210, D3, 5, 36),
    # inherited bounds B(5), B(6) (not part of the note under review)
    "5_all420": (420, ONE, 4, 12),
    "5_all420_b8": (420, ONE, 4, 8),
    "5_all210_b8": (210, ONE, 4, 8),
    "5_all1260_b8": (1260, ONE, 4, 8),
    "5_all840": (840, ONE, 4, 12),
    "6_all420": (420, ONE, 5, 12),
    "6_all132": (132, ONE, 5, 12),
}

if __name__ == "__main__":
    for tag in sys.argv[1:]:
        N, (core, base), nfree, bound = JOBS[tag]
        assert N % base == 0 and N % 2 == 0
        f = N // base
        run(tag, N, [f * e for e in core], nfree, bound)
