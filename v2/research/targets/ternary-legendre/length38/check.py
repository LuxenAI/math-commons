"""Integer replay for length 38. Python 3.8+, standard library only."""
from collections import Counter
from itertools import product

P = 19
N = 2 * P
ONE = (1,) + (0,) * (P - 1)
# A short generator certificate. Only the number of distinct powers matters.
GENERATOR = (1, 2, 2, 1, 2, 0, 2, 0, 0, 1, 1, 1, 0, 2, 1, 1, 0, 2, 0)
HAMOR = ("11222021110122020221102212010200110100",
         "00011020220212021120112110112022211020")


def require(test, detail):
    if not test:
        raise ValueError(detail)


def multiply(a, b):
    """Cyclic product over F_3, with degree below 19."""
    return tuple(sum(x * b[k-i] for i, x in enumerate(a)) % 3 for k in range(P))


def norm_one():
    require(sum(GENERATOR) % 3 == 1, "wrong augmentation")
    require(multiply(GENERATOR, GENERATOR[:1] + GENERATOR[:0:-1]) == ONE,
            "generator is not unitary")
    members = set()
    x = ONE
    for _ in range(3**9 + 1):
        members.add(x)
        x = multiply(x, GENERATOR)
    require(len(members) == 19684 and x == ONE, "incomplete norm-one list")
    return members


def sum_representatives(members):
    sums = {tuple((c-1) % 3 for c in row) for row in members}
    representatives = []
    while sums:
        x = sums.pop()
        representatives.append(x)
        for u, b, sign in product(range(1, P), range(P), (1, -1)):
            sums.discard(tuple(sign * x[(u*i+b) % P] % 3 for i in range(P)))
    return representatives


def masks(row):
    return tuple(sum(1 << i for i, digit in enumerate(row) if digit == c)
                 for c in range(3))


def interleave(mask):
    return sum(((mask >> i) & 1) << (2*i) for i in range(P))


def to_half_masks(row):
    even = tuple(interleave(m) for m in masks(row))
    odd = tuple(rotate(m, P) for m in even)
    return even, odd


def rotate(mask, shift):
    return ((mask >> shift) | (mask << (N-shift))) & ((1 << N)-1)


popcount = getattr(int, "bit_count", lambda x: bin(x).count("1"))


def search():
    members = norm_one()
    sums = sum_representatives(members)
    require(len(sums) == 32, "unexpected orbit count")
    # Each position belongs to exactly one intersection of U and V masks.
    # 2a_even = U + V, 2a_odd = U - V. The odd position is 2i+19.
    differences = [to_half_masks(v) for v in members]
    balanced = 0
    for u in sums:
        e, o = to_half_masks(u)
        for v, w in differences:
            zero = (e[0]&v[0]) | (e[1]&v[2]) | (e[2]&v[1]) | (o[0]&w[0]) | (o[1]&w[1]) | (o[2]&w[2])
            if popcount(zero) != 12:
                continue
            one = (e[0]&v[2]) | (e[1]&v[1]) | (e[2]&v[0]) | (o[0]&w[1]) | (o[1]&w[2]) | (o[2]&w[0])
            if popcount(one) != 13:
                continue
            balanced += 1
            two = ((1 << N) - 1) ^ (zero | one)
            for shift in range(1, P+1):
                matches = sum(popcount(mask & rotate(mask, shift)) for mask in (zero, one, two))
                if matches != 12:
                    break
            else:
                raise ValueError(f"constant agreement word found: {zero}, {one}, {two}")
    require(balanced == 123038, "unexpected number with the right content")
    print(f"{len(sums)} x {len(members)} combinations, {balanced} balanced, 0 with constant agreement")


def check_control():
    for word in HAMOR:
        require(len(word) == N and Counter(word) == {"0": 12, "1": 13, "2": 13}, "bad control")
    for s in range(1, N):
        counts = Counter((int(word[j]) - int(word[(j+s) % N])) % 3
                         for word in HAMOR for j in range(N))
        require(counts == {0: 24, 1: 26, 2: 26}, f"control failed at lag {s}")
    print("Hamor control passes all 37 shifts")


if __name__ == "__main__":
    check_control()
    search()
