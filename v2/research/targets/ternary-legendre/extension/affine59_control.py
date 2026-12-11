"""Independent, small controls for the length-59 constant-agreement search.

Uses polynomial arithmetic in F3[Z]/Phi_59 and a separate principal-character
lift. Each tested word is checked by direct symbol comparison at all 59 lags.
The default visits only small samples, never the full grid. Run with -h for
the exact printable record and digest conventions.

In the two primitive F_(3^29) components, a candidate with prescribed
autocorrelation differs from the quadratic-character seed by (t,t^-1).
Translations and digit negation remove the order-118 subgroup. The two
checked prime-order generators form a complement because 118, R and S are
pairwise coprime and multiply to 3^29-1. One representative on the first
factor and every element on the second cover all simultaneous decimations.
Only the first-factor zero row still has duplicate orbits.
"""

import argparse
from hashlib import sha256
from math import gcd, isqrt


P = 59
D = P - 1
N = 3**29 - 1
R, S = 28537, 20381027
ONE = (1,) + (0,) * (D - 1)


def require(ok, description):
    if not ok:
        raise ArithmeticError(description)


def reduce_phi(a):
    """Reduce an ordinary integer coefficient list by the monic Phi_59."""
    a = list(a)
    while len(a) > D:
        k = len(a) - P
        c = a.pop() % 3
        if c:
            for j in range(k, k + D):
                a[j] -= c
    return tuple(t % 3 for t in a) + (0,) * (D - len(a))


def mul(a, b):
    v = [0] * (2 * D - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                v[i+j] += x*y
    return reduce_phi(v)


def power(a, e):
    v = ONE
    while e:
        if e & 1:
            v = mul(v, a)
        e //= 2
        if e:
            a = mul(a, a)
    return v


def reverse(a):
    v = list(a) + [0]
    return reduce_phi([v[0]] + v[:0:-1])


def lift(a):
    """The unique length-59 digit polynomial with f(1)=0 and f mod Phi=a."""
    c = -sum(a) * pow(P, -1, 3) % 3
    return tuple((x+c) % 3 for x in (*a, 0))


def orbit(a, r):
    return {(a*sign*pow(3, j, r)) % r for sign in (1, -1) for j in range(29)}


def representatives():
    seen = set()
    ans = []
    for a in range(R):
        if a in seen:
            continue
        o = orbit(a, R)
        require(not (seen & o) and len(o) == (58 if a else 1), "first-factor orbit")
        seen |= o
        ans.append(a)
    require(len(ans) == 493 and len(seen) == R, "first-factor coverage")
    return ans


def generators():
    require((R*S)*118 == N and gcd(118*R, S) == gcd(118, R) == 1, "factorization")
    for r in (R, S):
        require(all(r % i for i in range(2, isqrt(r)+1)), "factor primality")
        require((r-1) % 58 == 0 and len(orbit(1, r)) == 58, "multiplier order")
    chi = tuple(0 if j == 0 else (1 if pow(j, 29, P) == 1 else 2) for j in range(P))
    seed = reduce_phi(chi)
    require(lift(seed) == chi and mul(seed, reverse(seed)) == reduce_phi([20]),
            "quadratic-character seed")
    h = reduce_phi([1, 1, 0, -1])
    hr = reverse(h)
    inv = power(hr, N-1)
    require(mul(hr, inv) == ONE, "h(reverse) is not a unit")
    g = mul(h, inv)
    require(mul(g, reverse(g)) == ONE, "ratio norm")
    u, v = power(g, N//R), power(g, N//S)
    require(u != ONE and power(u, R) == ONE and v != ONE and power(v, S) == ONE,
            "generator order")
    return seed, u, v


def record(a, b, polynomial):
    w = lift(polynomial)
    counts = tuple(w.count(t) for t in range(3))
    ma = [sum(x == w[(j+s) % P] for j, x in enumerate(w)) for s in range(P)]
    require(ma[0] == P and ma[1:] == ma[:0:-1], "match reversal")
    require(sum(ma) == sum(c*c for c in counts), "match total")
    require(sum(w) % 3 == 0, "principal transform")
    ac = [sum(x*w[(j+s) % P] for j, x in enumerate(w)) % 3 for s in range(P)]
    require(ac == [(20*(1+(s == 0))) % 3 for s in range(P)], "modular autocorrelation")
    return (f"{a} {b} " + "".join(map(str, w)) + " " + " ".join(map(str, counts))
            + " " + " ".join(map(str, ma[1:30])) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--row", nargs=2, type=int, metavar=("A", "B"), action="append",
                   help="print a b, 59 digits, three counts, then M(1)..M(29) for u^a v^b times the seed")
    args = p.parse_args()
    reps = representatives()
    seed, u, v = generators()
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (3, 7), (R-1, S-1), (871, 1491632)):
        f = mul(seed, mul(power(u, a), power(v, b)))
        w = lift(f)
        for k in (2, 3, P-1):
            s = (1 if pow(k, 29, P) == 1 else -1)
            i = next(i for i in range(29) if s*pow(3, i, P) % P == k)
            mult = s*3**i
            f2 = mul(seed, mul(power(u, a*mult % R), power(v, b*mult % S)))
            require(all((s*x - y) % 3 == 0 for x, y in zip(lift(f2),
                        (w[j*pow(k, -1, P) % P] for j in range(P)))), "simultaneous orbit action")
    if args.row:
        for a, b in args.row:
            print(record(a, b, mul(seed, mul(power(u, a % R), power(v, b % S)))), end="")
        return
    digest = sha256()
    passed = [0]*30
    for a in reps[:12]:
        f = mul(seed, power(u, a))
        for b in range(32):
            line = record(a, b, f)
            digest.update(line.encode("ascii"))
            _, _, _, *values = line.split()
            counts, matches = values[:3], values[3:]
            if counts == ["19", "20", "20"]:
                passed[0] += 1
                for k, m in enumerate(matches, 1):
                    if m != "19":
                        break
                    passed[k] += 1
            f = mul(f, v)
    require(passed == [41, 17, 3]+[0]*27, "changed small-rectangle match counts")
    require(digest.hexdigest() == "7722616794487f7cbc4ccf635ecdd735eae8350f1fa2e2c94c157b5f36429954",
            "changed small-rectangle records")
    print("seed, exact orders, all 493 first-factor orbits, and simultaneous action passed")
    print("composition and first three lag counts", *passed[:4])
    print("rows", 12*32, "SHA256", digest.hexdigest())


if __name__ == "__main__":
    main()
