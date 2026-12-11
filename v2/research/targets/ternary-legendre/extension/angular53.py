"""Necessary imaginary-quadratic norm test for a length-53 affine phase.

Use possible(factors, denominator) once the complete factorization of N
and its primes have been verified. See angular53.md for the hypotheses.
Python 3.12, python-flint 0.9.0. Run this file for direct controls.
"""
from functools import lru_cache
from math import isqrt, prod

from flint import fmpz

D = -159


def reduced(a, b):
    """Reduce the primitive positive form [a,b,c], b^2-4ac=-159."""
    while True:
        b = (b+a-1) % (2*a)-a+1
        c, remainder = divmod(b*b-D, 4*a)
        if remainder:
            raise ArithmeticError("nonintegral binary form")
        if a <= c:
            return a, abs(b) if a == c else b, c
        a, b = c, -b


def power_classes():
    """Forms of the first ten powers of one of the two dyadic primes."""
    result = {}
    b = 1
    for i in range(11):
        a = 2**i
        b = next(x for x in (b, b+a) if (x*x-D) % (4*a) == 0)
        form = reduced(a, b)
        if i < 10:
            result[form] = i
        elif form != (1, 1, 40):
            raise ArithmeticError("dyadic class does not have order ten")
    if len(result) != 10:
        raise ArithmeticError("repeated dyadic class")
    return result


CLASSES = power_classes()


@lru_cache(maxsize=65_536)
def prime_class(q):
    """Unoriented class in Z/5 of a certified odd prime of the split type."""
    if q % 3 != 1 or q % 53 not in (1, 52):
        raise ValueError("expected a prime above the prescribed split residues")
    b = int(fmpz(D % q).sqrtmod(q))
    if (b*b-D) % q:
        raise ArithmeticError("invalid square root of -159")
    if b % 2 == 0:
        b += q
    log = CLASSES[reduced(q, b)] % 5
    return min(log, -log % 5)


def possible(factors, denominator):
    """Test N/R using the certified prime-to-exponent mapping for N.

    A False result excludes this R under the hypotheses in angular53.md.
    Positive R must divide N. Each factor must be 2 or +/-1 modulo 53.
    """
    if denominator < 1:
        raise ValueError("expected a positive phase denominator norm")
    residual = []
    divisor = denominator
    for q, e in factors.items():
        if e < 1 or (q != 2 and (q < 2 or q % 53 not in (1, 52))):
            raise ValueError("invalid affine norm factor")
        v = e
        while divisor % q == 0:
            divisor //= q
            v -= 1
        if v < 0:
            raise ValueError("phase denominator does not divide energy norm")
        residual.append((q, v))
    if divisor != 1:
        raise ValueError("unlisted prime in phase denominator")
    if denominator % 3 != 1 or denominator % 2 == 0:
        return False

    states = {0}
    for q, v in residual:
        if q == 2:
            if v != 26:
                return False
            # One real dyadic place of degree 26, and no dyadic common ideal.
            shifts = (-26, 26)
        elif q % 3 == 2:
            if v % 2:
                return False
            continue
        elif not v or len(states) == 5:
            continue
        else:
            c = prime_class(q)
            shifts = range(-v, v+1, 2)
            states = {(x+s*c) % 5 for x in states for s in shifts}
            continue
        states = {(x+s) % 5 for x in states for s in shifts}
    return 0 in states


def direct(m, primitive_at_two=False):
    """Small independent control by 4m=a^2+159b^2."""
    for b in range(isqrt(4*m//159)+1):
        a2 = 4*m-159*b*b
        a = isqrt(a2)
        if a*a == a2 and (a-b) % 2 == 0:
            if not primitive_at_two or b % 2 or ((a-b)//2) % 2:
                return True
    return False


def controls():
    from binary import compatible, matches, shifts, verify_word
    from real_pair import mate_norm

    forms = {(a, b, (b*b-D)//(4*a)) for a in range(1, isqrt(159//3)+1)
             for b in range(-a, a+1) if (b*b-D) % (4*a) == 0
             and (b*b-D)//(4*a) >= a and (b >= 0 or (-b < a < (b*b-D)//(4*a)))}
    if forms != CLASSES.keys() or CLASSES[(3, 3, 14)] != 5:
        raise ArithmeticError("incomplete reduced-class table")

    primes = [q for q in range(5, 10000) if q % 3 == 1 and q % 53 in (1, 52)
              and fmpz(q).is_prime()]
    trials = 0
    for i, q in enumerate(primes):
        for r in [1]+primes[:i+1]:
            fs = {q: 1}
            if r > 1:
                fs[r] = fs.get(r, 0)+1
            if possible(fs, 1) != direct(q*r):
                raise ArithmeticError(f"norm-form discrepancy at {q*r}")
            trials += 1
    for q in (1, 211, 1483, 6679):
        fs = {2: 26, **({q: 1} if q > 1 else {})}
        if possible(fs, 1) != direct((2**26)*q, True):
            raise ArithmeticError("primitive dyadic control failed")
    if possible({107: 1}, 1) or not possible({107: 2}, 1):
        raise ArithmeticError("inert parity control")

    # Two genuine real-autocorrelation words, with even and odd energy norms.
    # The first is centered and the second has an explicitly checked phase.
    records = (
        (6045114929518507, 2398898704672836, 1, {2: 26, 536467: 1, 42385308670513: 1}),
        (379338089137430, 1724147856073321, 2965351,
         {125929: 1, 2965351: 1, 26216219592437923: 1}),
    )
    for e, f, r, factors in records:
        masks = (e, f, ((1<<53)-1)^e^f)
        d = [(17-sum(matches(w, s) for w in masks))//2 for s in shifts(53)]
        verify_word(masks, d)
        if mate_norm(d) != prod(q**v for q, v in factors.items()) or not all(
                fmpz(q).is_prime() for q in factors):
            raise ArithmeticError("incorrect control norm")
        if r == 1:
            if any((w >> j ^ w >> (-j % 53)) & 1 for w in masks for j in range(53)):
                raise ArithmeticError("torsion phase control")
        else:
            result = compatible(((r, 12, 1),))
            if result is None or e not in result[0] or any(w not in result[1] for w in masks[1:]):
                raise ArithmeticError("nontrivial phase control")
        if not possible(factors, r):
            raise ArithmeticError("genuine real word rejected")
    print(trials, "direct odd norm comparisons, four primitive dyadic comparisons, two real words")


def sample(path, count):
    """Benchmark on an ordered affine53_sieve or affine53_group JSONL stream."""
    import json
    from itertools import islice
    from time import process_time
    from real_pair import mate_norm

    before, after = set(), set()
    profiles = kept_profiles = tested = passed = 0
    angular_cpu = 0.0
    with open(path, encoding="ascii") as src:
        for line in islice(src, count):
            row = json.loads(line)
            if isinstance(row, dict):
                break
            _, d, patterns = row
            n = mate_norm(d+[-x for x in d])
            factors = {int(q): int(v) for q, v in fmpz(n).factor()}
            if prod(q**v for q, v in factors.items()) != n or not all(
                    fmpz(q).is_prime() for q in factors):
                raise ArithmeticError("sample factorization")
            keep = False
            for terms in patterns:
                r = prod(q**abs(t) for q, _, t in terms)
                start = process_time()
                match = possible(factors, r)
                angular_cpu += process_time()-start
                before.update(q for q, _, _ in terms)
                tested += 1
                if match:
                    after.update(q for q, _, _ in terms)
                    passed += 1
                    keep = True
            profiles += 1
            kept_profiles += keep
    print("profiles", profiles, "->", kept_profiles, "patterns", tested, "->", passed,
          "distinct support primes", len(before), "->", len(after),
          "filter CPU seconds", round(angular_cpu, 3))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", help="optional phase-pattern JSONL file")
    parser.add_argument("--count", default=2000, type=int)
    args = parser.parse_args()
    controls()
    if args.sample:
        sample(args.sample, args.count)
