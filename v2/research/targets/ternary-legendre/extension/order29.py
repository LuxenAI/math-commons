"""Binary quadratic-character eigenspace at 59 and the order-one example."""

from collections import Counter
from math import gcd, isqrt
from pathlib import Path
from runpy import run_path

P = 59
SQUARES = {i*i % P for i in range(P)}


def basis():
    """Solve chi*f=f in F_5, using the last 29 coordinates as variables."""
    chi = [0] + [1 if j in SQUARES else -1 for j in range(1, P)]
    rows = [[(chi[(i-j) % P] - int(i == j)) % 5 for j in range(P)] for i in range(P)]
    rank = 0
    for j in range(P):
        k = next((i for i in range(rank, P) if rows[i][j]), None)
        if k is None:
            continue
        if j != rank:
            raise ValueError("unexpected pivot column")
        rows[k], rows[rank] = rows[rank], rows[k]
        inv = pow(rows[rank][j], -1, 5)
        pivot = rows[rank] = [inv*x % 5 for x in rows[rank]]
        for i, row in enumerate(rows):
            if i != rank and row[j]:
                rows[i] = [(a-row[j]*b) % 5 for a, b in zip(row, pivot)]
        rank += 1
    if rank != 30 or any(any(row) for row in rows[rank:]):
        raise ValueError("unexpected rank")
    return [[-rows[i][j] % 5 for i in range(rank)] for j in range(rank, P)]


def subset_sums(columns):
    """Index by the binary assignment of these free coordinates."""
    table = [bytes(30)]
    for column in columns:
        table += [bytes((x+y) % 5 for x, y in zip(v, column)) for v in table]
    return table


def eigenvectors():
    cols = basis()
    left, right = subset_sums(cols[:15]), subset_sums(cols[15:])
    index = [[0]*5 for _ in range(30)]
    for j, vector in enumerate(right):
        for i, value in enumerate(vector):
            index[i][value] |= 1 << j
    allowed = [[mask[-a] | mask[(1-a) % 5] for a in range(5)] for mask in index]
    full = (1 << len(right)) - 1
    for i, row in enumerate(left):
        pool = full
        for a, mask in zip(row, allowed):
            pool &= mask[a]
            if not pool:
                break
        while pool:
            low = pool & -pool
            j = low.bit_length() - 1
            pool -= low
            head = [(a+b) % 5 for a, b in zip(row, right[j])]
            if any(x > 1 for x in head):
                raise ValueError("mask failed")
            tail = i + (j << 15)
            yield tuple(head + [(tail >> k) & 1 for k in range(29)])


def cyclotomic_norm(v):
    """Fraction-free determinant of the circulant divided by its row sum."""
    mat = [[v[(i-j) % P] for j in range(P)] for i in range(P)]
    previous = sign = 1
    for j in range(P-1):
        if mat[j][j] == 0:
            k = next(i for i in range(j+1, P) if mat[i][j])
            mat[k], mat[j] = mat[j], mat[k]
            sign = -sign
        for i in range(j+1, P):
            for k in range(j+1, P):
                num = mat[i][k]*mat[j][j] - mat[i][j]*mat[j][k]
                mat[i][k], remainder = divmod(num, previous)
                if remainder:
                    raise ValueError("inexact determinant division")
        previous = mat[j][j]
    norm, remainder = divmod(sign*mat[-1][-1], sum(v))
    if remainder:
        raise ValueError("nonintegral norm")
    return norm


def trial(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n)+1))


def prime_certificate():
    """Check complete factorizations of n-1, with an order witness per prime."""
    proved = set()
    for n, factors in [
        (7747679281, (2, 3, 5, 11, 17, 47, 3673)),
        (1985893080317329, (2, 3, 7, 13, 113, 383, 10504999)),
        (504734585293452338641, (2, 3, 5, 353, 1985893080317329)),
    ]:
        m = n-1
        for q in factors:
            if q not in proved and not trial(q):
                raise ValueError("unproved divisor")
            if m % q or not any(pow(a, n-1, n) == 1 and
                                gcd(pow(a, (n-1)//q, n)-1, n) == 1
                                for a in range(2, 12)):
                raise ValueError("missing order witness")
            while m % q == 0:
                m //= q
        if m != 1:
            raise ValueError("incomplete n-1 factorization")
        proved.add(n)


def represented(m):
    return any(isqrt(4*m-P*y*y)**2 == 4*m-P*y*y
               for y in range(isqrt(4*m//P)+1))


def example():
    source = list(map(int, "00111122221112220000222111000000001112220000222111222211110"))
    if len(source) != P or source[1:] != source[:0:-1]:
        raise ValueError("source is not symmetric")
    masks = []
    for digit in range(3):
        v = [int(x == digit) for x in source]
        masks.append([v[i]-v[i-1]+v[i-3] for i in range(P)])
    if [sum(v) for v in masks] != [19, 20, 20] or any(
            sorted(col) != [0, 0, 1] for col in zip(*masks)):
        raise ValueError("invalid partition")
    word = [col.index(1) for col in zip(*masks)]
    if any(all(word[i] == word[(t-i) % P] for i in range(P)) for t in range(P)):
        raise ValueError("reflection found")

    ell = cyclotomic_norm([1, -1, 0, 1] + [0]*(P-4))
    a, b, c = map(cyclotomic_norm, masks)
    if (ell != 16049063 or ell % P != 1 or gcd(a, gcd(b, c)) != ell
            or not trial(ell)):
        raise ValueError("unexpected common ideal")
    print("Asymmetric example:", "".join(map(str, word)))
    print("Common ideal norm:", ell)

    profile = []
    for s in range(1, P):
        counts = Counter((word[j]-word[(j+s) % P]) % 3 for j in range(P))
        if counts[1] != counts[2] or (counts[0]-19) % 2:
            raise ValueError("nonreal autocorrelation")
        profile.append((counts[0]-19)//2)
    # The cosine table in reflect.py is certified by integer sign changes.
    parameters = run_path(str(Path(__file__).with_name("reflect.py")))["parameters"]
    cosines = list(map(int, parameters(P).split()[2:]))
    half = profile[:29]
    upper = max(60*512 + 6*sum(v*cosines[k*s % P] for s, v in enumerate(half, 1))
                + 3*sum(map(abs, half)) for k in range(1, 30))
    if upper != 59418 or upper >= 120*512:
        raise ValueError("unexpected spectral bound")
    print("Maximum nonprincipal power at most", upper, "/ 512")
    squared = cyclotomic_norm([20] + [-x for x in profile])
    required = isqrt(squared)
    prime_certificate()
    q, r = 7747679281, 504734585293452338641
    if (required**2 != squared or required != 1889*q*r or not trial(1889)
            or 1889 % 3 != 2 or 1889 % P != 1 or q % P != P-1 or r % P != P-1):
        raise ValueError("unexpected complementary norm")
    if any(represented(m) for m in (709, 1889, 2243)):
        raise ValueError("unexpected quadratic representation")
    print("Required complementary norm:", required, "= 1889 *", q, "*", r)
    print("The forced common ideal norm 1889 fails the quadratic form test.")


if __name__ == "__main__":
    vectors = list(eigenvectors())
    expected = {tuple(int((i-t) % P in SQUARES) for i in range(P)) for t in range(P)}
    expected.add((0,)*P)
    if len(vectors) != 60 or set(vectors) != expected:
        raise ValueError("unexpected binary eigenvectors")
    print("Weight distribution:", dict(Counter(map(sum, vectors))))
    example()
