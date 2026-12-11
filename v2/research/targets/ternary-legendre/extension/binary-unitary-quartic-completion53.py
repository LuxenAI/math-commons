"""Complete the order-four-invariant deficient masks for the quartic-coset quotient at 53."""
from collections import Counter
from itertools import combinations


P = 53
FULL = (1 << P) - 1
H = tuple(sorted({pow(j, 4, P) for j in range(1, P)}))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bits(sites):
    return sum(1 << j for j in sites)


def rotate(word, lag, p=P):
    return ((word << lag) & ((1 << p) - 1)) | (word >> (p - lag))


def dilation(word, factor):
    return bits(j*factor % P for j in range(P) if word >> j & 1)


def product(word):
    result = 0
    for lag in H:
        result ^= rotate(word, lag)
    return result


def literal_product(word):
    return bits(j for j in range(P) if sum((word >> ((j-h) % P)) & 1 for h in H) % 2)


def deficient_masks():
    quartets = {tuple(sorted({i, -i % P, 23*i % P, -23*i % P})) for i in range(1, P)}
    require(len(quartets) == 13 and all(len(q) == 4 for q in quartets), "order-four orbits")
    candidates = {1 | bits(j for orbit in choice for j in orbit) for choice in combinations(quartets, 4)}
    canonical = {min(dilation(a, h) for h in H) for a in candidates}
    allowed = set()
    for a in candidates:
        b = literal_product(a)
        require(b == product(a), "first color convolution")
        if b.bit_count() == 17:
            allowed.add(a)
    a = min(allowed)
    require((len(candidates), len(canonical), len(allowed)) == (715, 55, 13)
            and allowed == {dilation(a, h) for h in H}, "deficient orbit census")
    return a, product(a)


def kernel(columns):
    pivots = {}
    basis = []
    for j, column in columns:
        assignment = 1 << j
        while column:
            pivot = column.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (column, assignment)
                break
            known, lifts = pivots[pivot]
            column ^= known
            assignment ^= lifts
        else:
            basis.append(assignment)
    return len(pivots), basis


def directed(word, lag, p):
    """Agreement and +1 differences; the remaining comparisons give -1."""
    u, v, w = word
    ru, rv, rw = (rotate(c, lag, p) for c in word)
    return ((u & ru).bit_count() + (v & rv).bit_count() + (w & rw).bit_count(),
            (v & ru).bit_count() + (w & rv).bit_count() + (u & rw).bit_count())


def literal_pair_counts(x, y):
    total = [[0, 0, 0] for _ in range(P-1)]
    for word in (x, y):
        digits = [next(d for d, row in enumerate(word) if row >> i & 1) for i in range(P)]
        for j in range(1, P):
            for i in range(P):
                total[j-1][(digits[(i+j) % P] - digits[i]) % 3] += 1
    return total


def check_controls():
    words = ("02112", "11202")
    for j in range(1, 5):
        counts = [0]*3
        for word in words:
            literal = Counter((int(word[(i+j) % 5]) - int(word[i])) % 3 for i in range(5))
            packed = tuple(bits(i for i, x in enumerate(word) if int(x) == d) for d in range(3))
            require(directed(packed, j, 5) == (literal[0], literal[1]), "lag direction")
            counts = [n+literal[d] for d, n in enumerate(counts)]
        require(counts == [2, 4, 4], "period-five pair")
    for support in ((1, 3, 12, 26, 35, 47), (7, 21, 32, 42, 49, 52)):
        forbidden = bits((8, 10, 12))
        rank, basis = kernel((j, product(1 << j) & forbidden) for j in support)
        generated = {0}
        for row in basis:
            generated |= {old ^ row for old in generated}
        brute = {bits(t) for n in range(7) for t in combinations(support, n)
                 if not (literal_product(bits(t)) & forbidden)}
        require(generated == brute and len(brute) == 1 << (6-rank), "small kernel")


def main():
    check_controls()
    a, b = deficient_masks()
    free = [j for j in range(P) if not (a >> j & 1)]
    rank, basis = kernel((j, product(1 << j) & b) for j in free)
    require(a == 35539769262337 and b == 1127103626368960 and rank == 16
            and len(basis) == 20, "normalized case or kernel dimension")
    images = [literal_product(row) for row in basis]
    require(all(not (row & a or image & b) and product(row) == image
                for row, image in zip(basis, images)), "invalid basis lift")
    f = g = first_balanced = both_balanced = 0
    passed = [0]*52
    solutions = []
    fourth_lag = Counter()
    for index in range(1 << len(basis)):
        if index:
            bit = (index & -index).bit_length() - 1
            f ^= basis[bit]
            g ^= images[bit]
        if f.bit_count() != 18:
            continue
        first_balanced += 1
        if g.bit_count() != 18:
            continue
        both_balanced += 1
        x, y = (a, f, FULL ^ a ^ f), (b, g, FULL ^ b ^ g)
        for j in range(1, P):
            m, n = directed(x, j, P)
            mm, nn = directed(y, j, P)
            if j == 4:
                literal = literal_pair_counts(x, y)
                require(literal[:3] == [[34, 36, 36]]*3, "first three integer lags")
                for lag in range(1, P):
                    p0, p1 = directed(x, lag, P)
                    q0, q1 = directed(y, lag, P)
                    require(literal[lag-1] == [p0+q0, p1+q1, 2*P-p0-q0-p1-q1],
                            "literal 52-lag check")
                fourth_lag[tuple(literal[3])] += 1
            if (m + mm, n + nn) != (34, 36):
                break
            passed[j-1] += 1
        else:
            solutions.append((f, g))
    print("A", a, "B", b, "rank", rank, "dimension", len(basis))
    print("physical", 1 << len(basis), "X balanced", first_balanced, "both balanced", both_balanced)
    print("survive lags 1 through j", passed)
    print("lag 4 counts for the last candidates", sorted(fourth_lag.items()))
    print("exact second-color masks", solutions)


if __name__ == "__main__":
    main()
