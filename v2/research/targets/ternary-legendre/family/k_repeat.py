"""Exact arithmetic for two repeated bases in k-repeat.md. No word search."""

from math import gcd, isqrt

H = 7
FIRST = (5, 11, 13)


def prime(p):
    return p >= 2 and all(p % j for j in range(2, isqrt(p)+1))


def powers(p, cap):
    n = p*p
    while n <= cap:
        yield n
        n *= p


def low_bases(cap):
    return sorted(n for p in FIRST for n in powers(p, cap))


def residue(P, R, e):
    """Other row Q, with PQ = -e mod 24 and 8PQ = -e mod R."""
    t = -e*P % 24  # every unit modulo 24 is its own inverse
    return t+24*(((-e-8*P*t)*pow(192*P, -1, R)) % R)


def first_bound():
    # A smallest repeated prime above 13 could only be 19.
    left = []
    right = []
    for q in (23, 29):
        for t, l in ((19, q), (q, 19)):
            for T in powers(t, 33*H*H*1200**2//10):
                for e in (1, -1):
                    S = (-e*pow(8*T, -1, H*l*l)) % (H*l*l)
                    if 1000 < S < 2300 and S*T > 10**8 and (S*T+e) % 24 == 0:
                        left.append((S, T, e))
        for i in (2, 3):
            for j in (2, 3):
                N = 19**i*q**j
                for e in (1, -1):
                    cap = 1200 if q == 23 else 800
                    for U in range((-e*pow(N, -1, 192)) % 192, cap, 192):
                        if U <= 700:
                            continue
                        k = (7*N*U-e)//8
                        if k <= 10**8:
                            continue
                        for S in range(1001, 2300):
                            if k % S:
                                continue
                            # 1/S + 1/T + 1/U + 1/N + 1/(19q) > 21/5000.
                            lhs = (S+k//S)*U*N*19*q + (U+N)*k*19*q + k*U*N
                            if 5000*lhs > 21*k*U*N*19*q:
                                right.append((S, k//S, U, N, q))
    if left != [(47**2, 19**4, -1)] or right:
        raise ValueError((left, right))
    print("First bound:", left, right)


def projection(F, G, L, k):
    """Possible multiples of a full row factor for this orientation."""
    f, g = F*F, G*G
    x = ((L//3)*pow(g, -1, f)) % f or f
    while 3*g*x < L:
        a = gcd(k, 3*x-f)
        if a > 1:
            yield a
        x += f


def inspect(count, U, N, e):
    d = H*U*N
    k, rem = divmod(d-e, 8)
    if rem or (k+e) % 24 or k <= 10**8 or (k*d) % 17 == 0:
        return
    if gcd(U, H) != 1 or gcd(H*U, N) != 1 or N <= 3250:
        return
    count[0] += 1
    L = 34*k*d+2
    left = list(projection(U, H*N, L, k))
    if not left:
        return
    count[1] += 1
    right = list(projection(H*U, N, L, k))
    if any(a*b % k == 0 for a in left for b in right):
        raise ValueError(f"survivor: {U=}, {N=}, {k=}, {e=}")


def check_rows(count, P, Q, U, e):
    d = 8*P*Q+e
    if d % (H*U) == 0:
        inspect(count, U, d//(H*U), e)


def other_cap(q, Q, U):
    # Q is one row factor. Bound its partner P by projection and density.
    cap = 33*H*H*U*U//10
    if Q > cap:
        return 0
    if Q > 33*U*U//10:
        cap = 33*U*U//10
    # 1/N < U/(PQ). Thus 1/P + U/(PQ) > 21/5000 - 1/q - 1/Q - 1/U.
    gap = (21*q-5000)*Q*U-5000*q*(Q+U)
    if gap > 0:
        cap = min(cap, 5000*q*U*(Q+U)//gap)
    return cap


def second_bound():
    counts = [[0, 0] for _ in range(7)]
    cap = 33*H*H*2200**2//10
    small = [u for u in range(701, 2200) if prime(u)]
    all_u = sorted([u for u in range(701, 68000) if prime(u)] +
                   [u for u in low_bases(67999) if u > 700])
    for q in range(300, 570):
        if not prime(q):
            continue
        for e in (1, -1):
            # Q divides d, hence U < 2200 and Q divides N.
            for Q in powers(q, 17*cap):
                # r is the base of U. Then S < 22000.
                for U in (1331, 2197):
                    R = H*U*Q
                    for S in range(1001, 22000):
                        if gcd(S, 24*R) != 1:
                            continue
                        T = residue(S, R, e)
                        if S < T <= cap:
                            check_rows(counts[0], S, T, U, e)
                # Otherwise U is prime. r divides k or N.
                for U in small:
                    R = H*U*Q
                    for P in low_bases(cap):
                        if P > 1000:
                            B = residue(P, R, e)
                            if 1000 < B <= cap:
                                check_rows(counts[1], P, B, U, e)
                    for D in low_bases(17*cap):
                        inspect(counts[2], U, Q*D, e)

            # Q divides k. P is the other full row power.
            for Q in powers(q, 7*17**3*4000**2//8+1):
                for P in range(residue(Q, H, e), 4001, 24*H):
                    if P <= 1000:
                        continue
                    for U in all_u:
                        if U >= 17*P:
                            break
                        check_rows(counts[3], P, Q, U, e)
                # For larger P, U < 2000. r divides U, P or N.
                if Q > cap:
                    continue
                for U in (1331,):
                    R = H*U
                    for P in range(residue(Q, R, e), other_cap(q, Q, U)+1, 24*R):
                        if P > 4000:
                            check_rows(counts[4], P, Q, U, e)
                for U in small:
                    if U >= 2000:
                        break
                    top = other_cap(q, Q, U)
                    if top <= 4000:
                        continue
                    for P in low_bases(top):
                        if P > 4000:
                            check_rows(counts[5], P, Q, U, e)
                    for D in low_bases(17*cap):
                        R = H*U*D
                        for P in range(residue(Q, R, e), top+1, 24*R):
                            if P > 4000 and gcd(P, 5*11*13*19*23*29*31*37*41*43*47) == 1:
                                check_rows(counts[6], P, Q, U, e)
    return counts


if __name__ == "__main__":
    first_bound()
    observed = second_bound()
    expected = [[10033, 1520], [5216, 1261], [15260, 1099], [1543, 135],
                [0, 0], [2, 0], [12331, 105]]
    if observed != expected:
        raise ValueError(f"coverage mismatch: {observed}")
    print("Second bound:", observed)
