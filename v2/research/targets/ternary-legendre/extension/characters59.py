"""Exact split-prime class controls for length 59. See characters59.md.

Use Python 3.8+ for the replay. The optional --bench uses python-flint
for heuristic lattice reduction, with every returned vector checked here.
"""
from functools import lru_cache
from math import gcd, isqrt
import sys

P = 59
FREQ = [pow(2, i, P) for i in range(58)]
MOD = (9, 59, 233)
OUT = (3, 59, 233)
W = (8, 18, 29)
CHI = {j: tuple(pow(w, i, m) for w, m in zip(W, MOD))
       for i, j in enumerate(FREQ)}
# Auxiliary prime, z, log bases, raw values for 709.
FIELDS = ((321184909, 183144565, (221069084, 183144565, 210588216), (3, 5, 38)),
          (364982851, 295965906, (161382306, 295965906, 150500659), (3, 43, 150)))


def require(ok):
    if not ok:
        raise ArithmeticError("length-59 character check failed")


@lru_cache(maxsize=8192)
def prime(q):
    if q <= 16049063 or q in (FIELDS[0][0], FIELDS[1][0]):
        return q > 1 and all(q % i for i in range(2, isqrt(q)+1))
    from flint import fmpz
    return bool(fmpz(q).is_prime())


@lru_cache(maxsize=8192)
def root(q):
    require(q % P == 1 and prime(q))
    return next(t for b in range(2, q) if (t := pow(b, (q-1)//P, q)) != 1)


def evaluate(v, z, q):
    x = 0
    for a in reversed(v):
        x = (x*z+a) % q
    return x


def direct(q):
    r = root(q)
    index = {pow(r, j, q): j for j in range(P)}
    v = [0]*P
    for x in range(2, q):
        v[index[pow(x*(1-x) % q, (q-1)//P, q)]] += 1
    return [a-v[i-1] for i, a in enumerate(v)]


@lru_cache(maxsize=2)
def parameters(field):
    ell, z, bases, _ = FIELDS[field]
    require(prime(ell) and pow(z, P, ell) == 1 and z != 1)
    tables = []
    for k, (m, a, w) in enumerate(zip(MOD, bases, W)):
        tab = {pow(a, i, ell): i for i in range(m)}
        require((ell-1) % (2*P*m) == 0 and pow(a, m, ell) == 1 and len(tab) == m)
        require(pow(w, 29, m) == m-1 and sum(CHI[j][k] for j in range(1, 30)) % m == 0)
        tables.append(tab)
    return tables


def raw(v, field=0):
    ell, z, _, _ = FIELDS[field]
    logs = parameters(field)
    c = [0, 0, 0]
    for j in FREQ:
        x = evaluate(v, pow(z, j, ell), ell)
        require(x != 0)
        for k, m in enumerate(MOD):
            c[k] += CHI[j][k]*logs[k][pow(x, (ell-1)//m, ell)]
    return tuple(x % m for x, m in zip(c, MOD))


def coefficient(q, v, field=None):
    """Check a Jacobi vector. Normalize all coordinates to 1 at q=709."""
    r = root(q)
    if field is None:
        field = int(q == FIELDS[0][0])
    require(q != FIELDS[field][0] and len(v) == P and all(type(x) is int for x in v))
    require(sum(v) == 0)
    require(sum(x*x for x in v) == 2*q)
    corr = [sum(a*b for a, b in zip(v, v[j:]+v[:j])) for j in range(1, 30)]
    require(sorted(corr) == [-q]+[0]*28)
    require(all(evaluate(v, pow(r, j, q), q) == 0 for j in range(1, 30)))
    vals = raw(v, field)
    require(vals[0] % 3 == 0)
    return tuple((x//d)*pow(y//d, -1, m) % m
                 for x, y, d, m in zip(vals, FIELDS[field][3], (3, 1, 1), OUT))


@lru_cache(maxsize=32768)
def cheap(q):
    """Classes modulo 3 and 59 with no Jacobi vector."""
    r = root(q)
    powers = [pow(r, j, q) for j in range(P)]
    b = sum((-1)**i*powers[j] for i, j in enumerate(FREQ)) % q
    require((b*b+59) % q == 0)
    if b % 2 == 0:
        b += q
    x, y = q, -b
    while True:
        y = (y+x-1) % (2*x)-x+1
        t, rem = divmod(y*y+59, 4*x)
        require(rem == 0)
        if x <= t:
            break
        x, y = t, -y
    c = {(1, 1, 15): 0, (3, 1, 5): 1, (3, -1, 5): 2}[x, y, t]
    u = 1
    for i in range(1, P):
        u = (u*pow(1-powers[i], pow(i, 14, P), q)) % q
    return c, powers.index(pow(u, (q-1)//P, q))


def local_unit():
    def mul(a, b):
        v = [0]*P
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                v[(i+j) % P] += x*y
        return [(x-v[-1]) % (P*P) for x in v]
    u = [1]
    require(sum(pow(i, 14, P) for i in range(1, P)) % P == 0)
    for i in range(1, P):
        t, a = pow(i, 14, P), [1]*i
        while t:
            if t % 2:
                u = mul(u, a)
            t //= 2
            a = mul(a, a)
    v = [1]
    for _ in range(58):
        v = mul(v, u)
    v[0] -= 1
    require(all(x % P == 0 for x in v) and sum(v) % P**2 == 0
            and sum(i*x for i, x in enumerate(v)) % P**2 == 0)


def determinant(a):
    # Absolute determinant of multiplication by a in Z[x]/(x^29+1).
    n = len(a)
    b = [[a[(i-j) % n]*(1 if i >= j else -1) for i in range(n)] for j in range(n)]
    prev = 1
    for i in range(n-1):
        j = next(j for j in range(i, n) if b[j][i])
        b[i], b[j] = b[j], b[i]
        for j in range(i+1, n):
            for k in range(i+1, n):
                val = b[i][i]*b[j][k]-b[j][i]*b[i][k]
                b[j][k], rem = divmod(val, prev)
                require(rem == 0)
        prev = b[i][i]
    return abs(b[-1][-1])


def relations():
    def half(a, b):
        return [int((j*a) % P+(j*b) % P < P) for j in FREQ[:29]]
    h = half(1, 1)
    d = determinant([2*x-1 for x in h])
    t = [determinant([x-y for x, y in zip(h, half(a, b))])
         for a, b in [(2, 2), (1, 2)]]
    require(t == [375272768187, 767164834554] and gcd(*t) == 41241)
    require(d == 2**28*t[0] and t[0] == 9*59*233*3033169)
    require(59*t[0] == 41241*(2**29+1))
    require(all(prime(q) for q in (*OUT, 3033169)))
    return t


def example():
    # Construct the half-system generator from the principal factor 1-X+X^3.
    q = 16049063
    r = root(q)
    j, = [j for j in FREQ if evaluate([1, -1, 0, 1], pow(r, j, q), q) == 0]
    v = [1, -1]+[0]*57
    for i in range(1, 30):
        t = j*pow(i, -1, P) % P
        v = [v[k]-v[(k-t) % P]+v[(k-3*t) % P] for k in range(P)]
    return q, v


def controls():
    require(prime(P) and len(CHI) == 58 and all(CHI[j][1] == pow(j, 43, P) for j in FREQ))
    print("relation determinants", *relations())
    local_unit()
    for field in range(2):
        v = direct(709)
        c = FIELDS[field][3]
        require(raw(v, field) == c)
        for j in FREQ:
            a = [v[i*pow(j, -1, P) % P] for i in range(P)]
            require(all((x*w-y) % m == 0 for x, w, y, m in
                        zip(raw(a, field), CHI[j], c, MOD)))
    for q, expected in [(709, (1, 1, 1)), (827, (0, 36, 89)),
                        (1063, (0, 49, 144)), (1889, (1, 16, 115)),
                        (2243, (2, 2, 140))]:
        v = direct(q)
        c = coefficient(q, v)
        require(c == expected == coefficient(q, v, 1) and c[:2] == cheap(q))
        print(q, *c)
    q, v = example()
    require(coefficient(q, v) == coefficient(q, v, 1) == (0, 0, 0)
            and cheap(q) == (0, 0))
    print(q, 0, 0, 0)
    try:
        coefficient(q, v[::-1])
    except ArithmeticError:
        return
    raise ArithmeticError("accepted reversed half-system")



def lattice(q):
    """Optional certificate search. A missed vector has no mathematical meaning."""
    from flint import fmpz_mat
    h, r, y = [1], root(q), 1
    for _ in range(29):
        y = y*r % q
        h = [(a-y*b) % q for a, b in zip([0]+h, h+[0])]
    h = [x-q if 2*x > q else x for x in h]
    rows = []
    for f in ([q], h):
        g = [a-b for a, b in zip([0]+f, f+[0])]
        for i in range(29):
            rows.append([0]*i+g+[0]*(P-i-len(g)))
    b = fmpz_mat(rows)
    for delta, eta in [(0.72, 0.83), (0.90, 0.60), (0.99, 0.51)]:
        b = b.lll(delta=delta, eta=eta)
        for row in b.tolist():
            v = list(map(int, row))
            if sum(x*x for x in v) == 2*q:
                return v
    return None


def bench():
    from time import process_time
    for q, expected in [(321184909, (1, 4, 48)), (364982851, (1, 30, 141))]:
        v = lattice(q)
        require(v is not None and coefficient(q, v) == expected and cheap(q) == expected[:2])
    for bits in (20, 32, 48, 64, 80, 96):
        q = (2**(bits-1)//118)*118+1
        qs = []
        while len(qs) < 50:
            q += 118
            if prime(q):
                qs.append(q)
        start = process_time()
        quick = [cheap(q) for q in qs]
        middle = process_time()
        count = 0
        for q, expected in zip(qs, quick):
            v = lattice(q)
            if v is not None:
                c = coefficient(q, v)
                require(c[:2] == expected and c == coefficient(q, v, 1))
                count += 1
        print(bits, count, round(middle-start, 4), round(process_time()-middle, 4), flush=True)


if __name__ == "__main__":
    controls()
    if sys.argv[1:] == ["--bench"]:
        bench()
    elif sys.argv[1:]:
        raise SystemExit("usage: characters59.py [--bench]")
