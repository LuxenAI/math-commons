"""Exact arithmetic checks for the twenty-bit obstruction. No LP solver."""
from fractions import Fraction
from math import comb


def require(condition):
    if not condition:
        raise ValueError('failed arithmetic check')


def main():
    y = {0: 1320, 1: -192, 2: 15, 18: 1, 20: -72}
    lower = 32 * (y[0] - 20*y[1] - sum(comb(20, t)*abs(y[t]) for t in (2, 18, 20)))
    require(lower == 65536)
    d = [sum(w * sum((-1)**i * comb(j, i) * comb(20-j, t-i)
                     for i in range(min(j, t)+1)) for t, w in y.items())
         for j in range(7)]
    require(d == [448, 64, 64, -64, -64, 32, 64])
    # Parseval bounds each integral coefficient by 32.
    for c in range(-32, 33):
        require(all(64*c*c >= m*c for m in d[1:]))
        require(2*c*c-c >= abs(c) and c*c-c >= 2*max(0, -c))
        require(c*c+c >= 2*max(0, -1-c))
    for a in range(8):
        x, y4, z = 136-3*a, -496+3*a, 392-a
        require(x+y4+z == 32-a and 2*x+4*y4+6*z == 640 and x+6*y4+15*z == 3040)
        require(4*y4+20*z == 8*(732-a))
        require(a*(7-a) <= 12)
    units = 12//2
    bad = units * comb(6, 4)//3
    remaining = units * comb(6, 3)//9
    edges = comb(20, 3)-732-(bad+remaining)//2
    density = Fraction(6*edges, 20**3)
    require(edges == 387 and density > Fraction(2871, 10000))
    print(f'{units} deficit units, at most {bad} bad sets, at least {edges} retained edges')
    print(f'Blow-up density >= {density} > 2871/10000')


if __name__ == '__main__':
    main()
