"""Exact Fourier dual for one outer gate with three double and ten single inputs."""
from math import comb

# Multiplier on the SUM of the signed values at each (heavy, light) layer.
SCALE = 144
Y = {
    (0, 0): 13284, (0, 1): -2268, (0, 2): 209, (0, 8): 16, (0, 10): -603,
    (1, 0): -6090, (1, 1): 642, (1, 9): 24, (1, 10): 60,
    (2, 0): 1872, (2, 3): -9, (2, 10): 54,
    (3, 2): -71, (3, 5): 15, (3, 8): -22, (3, 10): 27,
}


def kraw(n, j, t):
    return sum((-1)**r * comb(j, r) * comb(n-j, t-r)
               for r in range(min(j, t)+1))


def bound():
    # On the prescribed layers the sign equals 1 at zero, -1 at singletons.
    lower = 0
    for (k, t), y in Y.items():
        value = y if k+t == 0 else -y if k+t == 1 else -abs(y)
        lower += 32 * comb(3, k) * comb(10, t) * value
    penalty = 0
    for i in range(4):
        for j in range(7 - 2*i):
            d = 2**i * sum(y * kraw(3, i, k) * kraw(10, j, t)
                           for (k, t), y in Y.items())
            c = SCALE * 4**i
            a = d // (2*c)
            penalty += comb(3, i) * comb(10, j) * max(
                d*z-c*z*z for z in (a, a+1))
    return lower, penalty


if __name__ == '__main__':
    lower, penalty = bound()
    if lower - penalty != SCALE * 1102 or 1102 <= 32**2:
        raise ValueError('invalid Fourier dual')
    print(f'({lower} - {penalty}) / {SCALE} = 1102 > 1024')
