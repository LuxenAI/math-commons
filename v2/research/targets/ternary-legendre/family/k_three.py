"""Square-free check for exactly three changes and one unchanged prime."""

from bisect import bisect_left, bisect_right
from math import gcd, isqrt

LIMIT = 102
MAX_ROW = 33*7*7*LIMIT*LIMIT//10
PRIME = bytearray(b'\x01')*(MAX_ROW+1)
PRIME[0] = PRIME[1] = 0
for q in range(2, isqrt(MAX_ROW)+1):
    if PRIME[q]:
        PRIME[q*q::q] = bytes(1 + (MAX_ROW - q*q)//q)
PRIMES = [x for x in range(5, MAX_ROW+1) if PRIME[x] and x != 17]
SMALL = PRIMES[:bisect_right(PRIMES, LIMIT)]


def projection(F, G, P, L):
    # 3G^2 x + 3F^2 y = L with P dividing 3x - F^2.
    f, g = F*F, G*G
    x = ((L//3)*pow(g, -1, f)) % f or f
    while 3*g*x < L:
        if (3*x-f) % P == 0:
            return True
        x += f
    return False


def row_residue(P, R, e):
    # PQ == -e mod 24, 8PQ + e == 0 mod R.
    q = (-e*pow(P, -1, 24)) % 24
    return q + 24*(((-e-8*P*q)*pow(192*P, -1, R)) % R)


def small_s(H):
    for S in SMALL:
        if S == H:
            continue
        cols = [q for q in PRIMES[:bisect_left(PRIMES, 17*S)]
                if q not in (S, H)]
        for U in cols:
            for V in cols:
                if U == V:
                    continue
                inv = pow(H*U*V, -1, 192*S)
                for e in (1, -1):
                    Z = ((e+8*S*((-e*S) % 24))*inv) % (192*S)
                    if Z >= V or Z < 5 or not PRIME[Z] or Z in (U, S, H, 17):
                        continue
                    T = (H*U*V*Z-e)//(8*S)
                    if T > S:
                        yield S, T, U, V*Z, e, False


def small_u(H):
    for U in SMALL:
        if U == H:
            continue
        R = H*U
        for P in PRIMES[bisect_right(PRIMES, LIMIT):bisect_right(PRIMES, 33*U*U//10)]:
            for e in (1, -1):
                start = row_residue(P, R, e)
                for Q in range(start, 33*R*R//10+1, 24*R):
                    if Q <= LIMIT or Q == P or not PRIME[Q]:
                        continue
                    N = (8*P*Q+e)//R
                    yield P, Q, U, N, e, True


def small_v(H):
    for V in SMALL:
        if V == H:
            continue
        for Z in SMALL:
            if Z >= V or Z == H:
                continue
            N = V*Z
            R = H*N
            cap = (17*R+1)//8
            for S in PRIMES[bisect_right(PRIMES, LIMIT):bisect_right(PRIMES, cap)]:
                for e in (1, -1):
                    T = row_residue(S, R, e)
                    if not S < T <= cap or not PRIME[T]:
                        continue
                    U = (8*S*T+e)//R
                    if LIMIT < U < 17*S:
                        yield S, T, U, N, e, False


def check(H, generate):
    count = partial = 0
    for P, Q, U, N, e, fixed in generate(H):
        k, d = P*Q, H*U*N
        if d != 8*k+e or (k+e) % 24:
            raise ValueError('invalid residue')
        if k <= 10**8 or (k*d) % 17 == 0 or gcd(U*H, N) != 1 or gcd(U, H) != 1:
            continue
        count += 1
        L = 34*k*d+2
        for A, B in (((P, Q),) if fixed else ((P, Q), (Q, P))):
            if projection(U, H*N, A, L):
                partial += 1
                if projection(H*U, N, B, L):
                    raise ValueError(f'survivor: {H=}, {U=}, {N=}, {A=}, {B=}, {e=}')
    return count, partial


if __name__ == '__main__':
    coverage = {
        5: ((7923, 121), (601872, 169), (10669, 2)),
        7: ((9306, 156), (836802, 278), (16333, 4)),
    }
    for H, expected in coverage.items():
        for generate, target in zip((small_s, small_u, small_v), expected):
            observed = check(H, generate)
            if observed != target:
                raise ValueError(f"coverage mismatch: {observed} != {target}")
            print(H, generate.__name__, observed, flush=True)
