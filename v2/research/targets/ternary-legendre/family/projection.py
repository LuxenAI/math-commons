"""Exact prime-power projection tests for 17 columns. All bounds use integers."""
import argparse
from collections import Counter
from itertools import product, combinations
from math import isqrt, prod


def primes(bound):
    keep = bytearray(b"\1")*(bound+1)
    for p in range(2, bound+1):
        if keep[p]:
            yield p
            for j in range(p*p, bound+1, p):
                keep[j] = 0


def powers(n, basis):
    """Return full prime powers, with no repeated base prime."""
    out = []
    for r in basis:
        if r*r > n:
            break
        if n % r == 0:
            v = 1
            while n % r == 0:
                v *= r
                n //= r
            out.append(v)
    if n > 1:
        out.append(n)
    return out


def blocks(parts):
    """All coprime unordered factorizations with both parts nontrivial."""
    d = prod(parts)
    for mask in range(1, 1 << (len(parts)-1)):
        a = prod(t for j, t in enumerate(parts) if mask >> j & 1)
        yield a, d//a


def even_at_two(n, s):
    # An odd power of 2 is conjugation at order 3*s if this test passes.
    # This sufficient test is safe even for nonprime s.
    odd = s-1
    while odd % 2 == 0:
        odd //= 2
    return pow(2, odd, s) != s-1 or (n & -n).bit_length() % 2 == 1


def gamma_choices(ss, rr, energy):
    # X,Y are the two normalized rational powers. Their allowed ranges
    # have length < 1.45 in units of b² and a² respectively.
    choices = [dict() for _ in ss]
    for a, b in blocks(rr):
        aa, bb = a*a, b*b
        x = (energy//3)*pow(aa, -1, bb) % bb
        while 3*aa*x < energy:
            y, rem = divmod(energy//3 - aa*x, bb)
            if rem:
                raise ValueError("bad CRT arithmetic")
            if x > 0 and y > 0:
                for j, s in enumerate(ss):
                    if (3*x-bb) % s or (3*y-aa) % s:
                        continue
                    # Nonzero compressed entries in each component.
                    if s*s > bb + (s-1)*3*x or s*s > aa + (s-1)*3*y:
                        continue
                    ok = even_at_two(x, s) and even_at_two(y, s)
                    choices[j][a, b] = ok or choices[j].get((a, b), False)
                    if j:
                        choices[j][b, a] = choices[j][a, b]
            x += bb
    return choices


def moment(r, u, v, energy):
    """Check a possible residue of the sum of the normalized correlation."""
    n = r-1
    B = energy//48
    c = B*pow(u*u, -1, v*v) % (v*v)
    # All nonprincipal values lie in [lo/den, hi/den].
    den = (u*v)**2
    lo = -c*u*u
    hi = lo+B
    residue = (4*v*v-3*c)*pow(3*v*v, -1, r) % r
    lower = -(n*hi//den)
    upper = (-n*lo)//den
    for m in range(lower+(residue-lower) % r, upper+1, r):
        z = m % n
        if r*z*(n-z)*den**2 <= (n*hi+m*den)*(-m*den-n*lo):
            return True
    return False


def level(k, d, basis):
    if k*d % 17 == 0:
        return "not coprime"
    ss = powers(k, basis)
    if len(ss) < 2:
        return "one prime in k"
    rr = powers(d, basis)
    if len(rr) < 2:
        return "one prime in d"
    L = 2*(17*k*d+1)
    if L % 48:
        raise ValueError("wrong congruence class")
    choices = gamma_choices(ss, rr, L)
    if not all(choices):
        return "gamma"
    best = "alpha energy"
    for coloring in product(*choices):
        splits = []
        for r in rr:
            # If gamma_1 vanishes on r*s then alpha_2 vanishes there.
            u = prod(s for s, (a, b) in zip(ss, coloring) if a % r == 0)
            v = k//u
            if 16*r*r*(u*u+v*v) > 128*k*k+(r-1)*L:
                break
            splits.append((r, u, v))
        else:
            if best == "alpha energy":
                best = "alpha moment"
            if all(moment(r, u, v, L) for r, u, v in splits):
                best = "parity"
                if all(c[key] for c, key in zip(choices, coloring)):
                    return "survives"
    return best


def scan(limit):
    basis = list(primes(isqrt(8*limit+1)))
    counts, late = Counter(), []
    for e in (-1, 1):
        for k in range(24-e, limit+1, 24):
            d = 8*k+e
            result = level(k, d, basis)
            counts[result] += 1
            if result in ("alpha moment", "parity", "survives"):
                late.append((e*k, result))
    return counts, late


def control():
    factors = (5, 7, 11, 13)
    rows = []
    for n in range(1, 5):
        for part in combinations(factors, n):
            d = prod(part)
            for e in (-1, 1):
                if (d-e) % 8 == 0 and (d-e)//8*d % 24 == 7:
                    rows.append(((d-e)//8, d))
    if rows != [(1, 7)]:
        raise ValueError("unexpected prime-power exception")
    if not moment(7, 1, 1, 240):
        raise ValueError("lost the length-119 control")
    if even_at_two(258, 59) or not even_at_two(4, 59) or not even_at_two(2, 23):
        raise ValueError("bad self-conjugacy or valuation test")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=1_000_000)
    args = ap.parse_args()
    control()
    counts, late = scan(args.limit)
    if args.limit in (1_000_000, 10_000_000):
        expected = {1_000_000: (83332, 5, 0), 10_000_000: (833332, 15, 1)}
        if ((sum(counts.values()), counts["alpha moment"], counts["parity"])
                != expected[args.limit] or counts["survives"]):
            raise ValueError(f"unexpected coverage or surviving parameters {counts}")
    if args.limit == 10_000_000 and (counts != Counter({
            "one prime in k": 156124, "not coprime": 98039, "gamma": 468164,
            "one prime in d": 110989, "alpha moment": 15, "parity": 1})
            or [u for u, result in late if result == "parity"] != [-1613473]):
        raise ValueError("unexpected last case")
    if args.limit == 100_000_000:
        import json
        from pathlib import Path
        receipt = json.loads(Path(__file__).with_name("projection-receipt.json").read_text())
        if receipt != {"limit": 100_000_000, "parameter_count": sum(counts.values()),
                       "first_rejection": dict(counts),
                       "last_cases": [list(item) for item in sorted(late)]} or counts["survives"]:
            raise ValueError("projection replay differs from the large checked run")
    print(f"{sum(counts.values())} signed parameters with 1 < |u| <= {args.limit}")
    print(dict(counts))
    print("Cases reaching the last test:", late)
    if counts["survives"]:
        raise SystemExit("Unresolved parameters survived the projection tests.")
