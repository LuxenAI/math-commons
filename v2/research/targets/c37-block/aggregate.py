"""All normalized (14,5) aggregate spectra passing the integer energy bound."""
from itertools import product
from math import comb, isqrt


def energy(total, size):
    q, r = divmod(total, size)
    return size*q*q + r*(2*q+1)


def profiles():
    # A0, A1, A2 by Cauchy. A3, A4, A5 by the first two moments and top sign.
    for a, b, c in product(*(range(-isqrt(256*comb(14, j)), isqrt(256*comb(14, j))+1)
                             for j in range(3))):
        fixed = a*a + energy(b, 14) + abs(c)
        if fixed > 256:
            continue
        for top in (0, 1):
            e = 16*(1-top)-a-c
            odd = 16*top-b
            twice_f = 224-b-2*c-4*e-3*odd
            if twice_f % 2:
                continue
            f = twice_f//2
            d = odd-f
            if fixed + abs(d) + abs(e) + abs(f) > 256:
                continue
            pair = c+3*d+6*e+10*f
            if pair % 8 or not 91 <= pair//8 <= 182:
                continue
            A = (a,b,c,d,e,f)
            layers = []
            for t in range(15):
                signed = sum(x*sum((-1)**i*comb(j,i)*comb(14-j,t-i)
                                   for i in range(min(t,j)+1))
                             for j,x in enumerate(A))
                count, rem = divmod(16*comb(14,t)-signed, 32)
                if rem or not 0 <= count <= comb(14,t):
                    break
                layers.append(count)
            if len(layers) == 15:
                yield A, layers


if __name__ == '__main__':
    records = list(profiles())
    if len(records) != 29 or any(B[14] != 1 or B[13] > 2 or B[2] < 89 for _, B in records):
        raise ValueError('unexpected aggregate spectrum')
    print('29 necessary profiles. All have B14 = 1, B13 <= 2, B2 >= 89.')
    for z in range(3):
        bound = (256 - energy(16+2*z, 11) - (74+4*z) - (50+2*z))//3
        print('z =', z, 'budget =', bound)
