"""Test weight and lag congruences on color masks for a binary cyclic unit."""
import argparse
from itertools import combinations


def mask(sites):
    return sum(1 << j for j in sites)


def rotate(x, s, p):
    return ((x << s) & ((1 << p)-1)) | (x >> (p-s))


def multiply(x, support, p):
    result = 0
    for s in support:
        result ^= rotate(x, s, p)
    return result


def terms(support, p):
    """Return the nonzero square-free monomials of the weight-discrepancy bit."""
    k = len(support)
    assert k % 4 == 1
    shifts = [rotate(mask(support), j, p) for j in range(p)]
    monomials = [1 << j for j in range(p)] if (k-1)//4 % 2 else []
    for i, j in combinations(range(p), 2):
        both = shifts[i] & shifts[j]
        overlap = both.bit_count()
        assert overlap % 2 == 0
        pair = (1 << i) | (1 << j)
        if overlap % 4 == 2:
            monomials.append(pair)
        for n in range(j+1, p):
            if (both & shifts[n]).bit_count() % 2:
                monomials.append(pair | (1 << n))
    return monomials


def bit(x, monomials):
    return sum((x & m) == m for m in monomials) % 2


def agreement(row, lag, p):
    return sum((x & rotate(x, lag, p)).bit_count() for x in row)


def lag_pass(row, lag, p, discrepancy):
    h = (p+1)//3
    parity = sum(discrepancy(x ^ rotate(x, lag, p)) for x in row)
    return (parity - agreement(row, lag, p) + h-1) % 2 == 0


def control():
    p, full = 11, (1 << 11)-1
    support = {j*j % p for j in range(1,p)}
    monomials = terms(support, p)
    transform = [multiply(x, support, p) for x in range(full+1)]
    bits = [bit(x, monomials) for x in range(full+1)]
    for x, y in enumerate(transform):
        assert (y.bit_count()-x.bit_count()) % 8 == 4*bits[x]

    physical = tested = passed = 0
    for sites in combinations(range(p), 3):
        a = mask(sites)
        for second in combinations(sorted(set(range(p))-set(sites)), 4):
            b = mask(second)
            row = (a,b,full^a^b)
            mate = tuple(transform[x] for x in row)
            if mate[0] & mate[1] or [x.bit_count() for x in mate] != [3,4,4]:
                continue
            physical += 1
            for s in range(1, p//2+1):
                direct = (agreement(row,s,p)+agreement(mate,s,p)-6) % 4 == 0
                assert lag_pass(row,s,p,bits.__getitem__) == direct
                tested += 1
                passed += direct
    assert (physical, tested, passed) == (1210,6050,3850)
    print("11: all 2048 mask discrepancies verified;", physical, "physical balanced rows,",
          tested, "lag checks,", passed, "pass the agreement congruence")


def shapes(support, p):
    # Every triple can be translated to include 0. Canonicalize under H and translation.
    reps = set()
    for j,k in combinations(range(1,p),2):
        triple = (0,j,k)
        rep = min(tuple(sorted(d*(x-a) % p for x in triple)) for a in triple for d in support)
        reps.add(rep)
    s = mask(support)
    odd = sorted((b,c) for _,b,c in reps
                 if (s & rotate(s,b,p) & rotate(s,c,p)).bit_count() % 2)
    assert len(reps) == 34 and len(odd) == 14
    print("53: odd triple representatives (0,b,c):", odd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--masks", type=int, nargs=2, metavar=("DEFICIENT", "SECOND"),
                        help="17- and 18-site decimal masks at 53")
    parser.add_argument("--support", type=int, help="binary weight-13 unit mask; default fourth powers")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run with assertions enabled")
    p, full = 53, (1 << 53)-1
    quartic = {pow(j,4,p) for j in range(1,p)}
    if args.support is None:
        support = quartic
    elif args.support < 0 or args.support > full or args.support.bit_count() != 13:
        parser.error("expected a 53-site support of weight 13")
    else:
        support = {j for j in range(p) if args.support >> j & 1}
    monomials = terms(support, p)
    if args.masks is None:
        control()
        for size in (17,18):
            for d in range(1,p):
                x = mask([i*d % p for i in range(size)])
                y = multiply(x, support, p)
                assert (y.bit_count()-size) % 8 == 4*bit(x, monomials)
        print("53: checked weights on 104 dilated interval masks")
        if support == quartic:
            shapes(support, p)
        return
    a,b = args.masks
    if min(a,b) < 0 or (a|b) > full or a&b or (a.bit_count(),b.bit_count()) != (17,18):
        parser.error("expected disjoint 17- and 18-site masks in 0..52")
    row = (a,b,full^a^b)
    discrepancy = lambda x: bit(x, monomials)
    print("weight-discrepancy bits:", [discrepancy(x) for x in row])
    print("lags failing the necessary agreement congruence:",
          [s for s in range(1,p//2+1) if not lag_pass(row,s,p,discrepancy)])


if __name__ == "__main__":
    main()
