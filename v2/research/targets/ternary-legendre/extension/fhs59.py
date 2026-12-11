"""Check the optimal ternary frequency-hopping witness and the last affine candidates."""
from collections import Counter
from affine59_control import P, generators, lift, mul, power, require

WORD = "02101011101222011210211022201012212010000221220222120110001"
LAST = [(214,16929642,146394859086999568,315400013287066702),
        (497,18548277,289861640852086969,159917742926615042),
        (793,15045625,335832100270776870,23681806115260480)]


def matches(w):
    return [sum(w[i] == w[(i+s) % P] for i in range(P)) for s in range(1, P)]


def main():
    w = tuple(map(int, WORD))
    require(len(w) == P and Counter(w) == {0: 19, 1: 20, 2: 20}, "wrong witness")
    m = matches(w)
    require(Counter(m) == {17: 4, 18: 8, 19: 30, 20: 16}, "wrong witness profile")
    print("witness histogram over 58 lags", sorted(Counter(m).items()))
    seed, a, b = generators()
    for (i, j, mask1, mask2), expected in zip(LAST, (19, 19, 20)):
        w = lift(mul(seed, mul(power(a, i), power(b, j))))
        require(Counter(w) == {0: 19, 1: 20, 2: 20}, "last word composition")
        require(all(x == ((mask1>>t)&1)+2*((mask2>>t)&1) for t, x in enumerate(w)),
                "last word reconstruction")
        m = matches(w)
        s = next(s for s, x in enumerate(m, 1) if x != 19)
        require((s, m[s-1]) == (expected, 22), "wrong final lag or agreement")
        print(i, j, "fails at lag", s, "with", m[s-1], "agreements")


if __name__ == "__main__":
    main()
