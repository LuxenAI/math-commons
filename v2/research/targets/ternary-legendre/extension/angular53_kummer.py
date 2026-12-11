"""Two unramified angular characters for odd affine energy norms at 53.

Python 3.12 and python-flint 0.9.0. Run this file for the exact primary-unit
checks, finite-field controls and real-word tests. See angular53_kummer.md.
"""
from functools import lru_cache
from math import prod

from flint import fmpz, fmpz_mod_poly_ctx, fmpz_poly

from jacobi53 import root

P = 53
EXPONENTS = (7, 23)
WEIGHTS = tuple(tuple(pow(j, -b-1, P) for b in EXPONENTS) for j in range(1, P//2+1))
POWERS = tuple(tuple(pow(j, b, P) for j in range(1, P)) for b in EXPONENTS)
LAGS = tuple(pow(2, i, P) for i in range(P//2))


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def primary_units():
    """Compute each U_b in Z[eta]/53^2, eta a primitive 159th root."""
    ctx = fmpz_mod_poly_ctx(P**2)
    phi = ctx(fmpz_poly.cyclotomic(3*P).coeffs())
    x = ctx.gen()
    omega = x.pow_mod(P, phi)
    omega2 = omega.mul_mod(omega, phi)
    delta = (omega-omega2)*pow(3, -1, P**2)
    units = []
    for j in range(1, P):
        zj = x.pow_mod(3*j, phi)
        w = omega2.mul_mod(zj, phi)
        geometric = sum(w.pow_mod(k, phi) for k in range(P))
        g = (delta*(1-omega*zj)*geometric) % phi
        need((g*(1-w)-(1+omega)*(1-omega*zj)) % phi == 0, "unit denominator")
        units.append(g)
    residue = fmpz_mod_poly_ctx(P)
    cubic = residue([1, 1, 1])
    for powers, expected in zip(POWERS, (40, 32)):
        value = ctx.one()
        for g, e in zip(units, powers):
            value = value.mul_mod(g.pow_mod(e, phi), phi)
        coeffs = list(map(int, (value-1).coeffs()))
        need(all(c % P == 0 for c in coeffs), "unit below valuation 52")
        remainder = residue([c//P for c in coeffs]) % (cubic*cubic)
        need(remainder == expected*(residue.gen()+1)*cubic, "unit valuation changed")


class QuadraticField:
    """Pairs x+y*sqrt(d) in an odd finite field of square order."""
    def __init__(self, q, d):
        self.q = q
        self.d = d

    def mul(self, a, b):
        x, y = a
        u, v = b
        return (x*u+self.d*y*v) % self.q, (x*v+y*u) % self.q

    def power(self, a, n):
        value = (1, 0)
        while n:
            if n % 2:
                value = self.mul(value, a)
            a = self.mul(a, a)
            n //= 2
        return value

    def inverse(self, a):
        x, y = a
        h = pow((x*x-self.d*y*y) % self.q, -1, self.q)
        return x*h % self.q, -y*h % self.q


@lru_cache(maxsize=1)
def power_polynomials():
    """Represent each primary unit up to a 53rd power by an integral polynomial."""
    phi = fmpz_poly.cyclotomic(159)
    x = fmpz_poly([0, 1])
    powers = [x**i % phi for i in range(159)]
    w, w2 = powers[53], powers[106]
    gs = {}
    for j in range(1, P):
        geometric = sum(powers[(3*j+106)*k % 159] for k in range(P))
        numerator = ((w-w2)*(1-w*powers[3*j])*geometric) % phi
        coeffs = list(map(int, numerator.coeffs()))
        need(all(v % 3 == 0 for v in coeffs), "nonintegral cyclotomic unit")
        gs[j] = fmpz_poly([v//3 for v in coeffs])
    result = []
    for b in EXPONENTS:
        value = fmpz_poly([1])
        for j in range(1, 27):
            # g_{-j}=1/g_j. Combine opposite indices modulo 53rd powers.
            e = (2*pow(j, b, P)) % P
            base = gs[j] if e <= 26 else gs[P-j]
            e = min(e, P-e)
            while e:
                if e % 2:
                    value = (value*base) % phi
                base = (base*base) % phi
                e //= 2
        result.append(tuple(map(int, value.coeffs())))
    return tuple(result)


@lru_cache(maxsize=8192)
def prime_data(q):
    """Normalized Artin coordinates and traces z^j+z^-j for a certified prime q."""
    if q % 3 != 1 or q % P not in (1, P-1):
        raise ValueError("expected a split angular prime")
    w = next(v for base in range(2, q) if (v := pow(base, (q-1)//3, q)) != 1)
    need((1+w+w*w) % q == 0, "cube root")
    if q % P == 1:
        z = root(q)
        roots = [1]
        for _ in range(1, P):
            roots.append(roots[-1]*z % q)
        eta = roots[18]*w*w % q
        values = []
        for coeffs in power_polynomials():
            u = 0
            for c in reversed(coeffs):
                u = (u*eta+c) % q
            values.append(roots.index(pow(u, (q-1)//P, q)))
        return tuple(values), tuple((roots[j]+roots[-j]) % q for j in range(P))

    d = next(a for a in range(2, q) if pow(a, (q-1)//2, q) == q-1)
    field = QuadraticField(q, d)
    for k in range(1, q):
        norm_one = field.mul((k, -1), field.inverse((k, 1)))
        z = field.power(norm_one, (q+1)//P)
        if z != (1, 0):
            break
    else:
        raise ArithmeticError("missing quadratic 53rd root")
    roots = [(1, 0)]
    for _ in range(1, P):
        roots.append(field.mul(roots[-1], z))
    need(field.mul(roots[-1], z) == (1, 0), "quadratic residue degree")
    eta = field.mul(roots[18], (w*w % q, 0))
    values = []
    for coeffs in power_polynomials():
        a, b = 0, 0
        for c in reversed(coeffs):
            a, b = ((a*eta[0]+d*b*eta[1]+c) % q, (a*eta[1]+b*eta[0]) % q)
        u = (a, b)
        need((a*a-d*b*b) % q == 1, "quadratic residue norm")
        values.append(-roots.index(field.power(u, (q+1)//P)) % P)
    return tuple(values), tuple(2*a % q for a, _ in roots)


def chebyshev(y, modulus, last):
    values = [2, y]
    for _ in range(2, last+1):
        values.append((y*values[-1]-values[-2]) % modulus)
    return values


def lifted_traces(traces, q, e):
    if e == 1:
        return traces
    modulus, y = q, traces[1]
    for _ in range(1, e):
        modulus *= q
        values = chebyshev(y, modulus, 26)
        deriv = [0, 1]
        for i in range(2, 27):
            deriv.append((values[i-1]+y*deriv[-1]-deriv[-2]) % q)
        f = 1+sum(values[1:])
        need(f % (modulus//q) == 0, "trace lift input")
        y = (y-f*pow(sum(deriv[1:]), -1, q)) % modulus
    values = chebyshev(y, modulus, 52)
    need((1+sum(values[1:27])) % modulus == 0, "trace lift output")
    return values


def local_rows(q, e, d):
    c, traces = prime_data(q)
    xs = lifted_traces(traces, q, e)
    modulus = q**e
    places = []
    for j in range(1, 27):
        value = (18-sum(a*xs[j*h % P] for a, h in zip(d, LAGS))) % modulus
        if value % q:
            continue
        v = 0
        while v < e and value % q == 0:
            v += 1
            value //= q
        a, b = WEIGHTS[j-1]
        places.append((j, v, a*c[0] % P, b*c[1] % P))
    need(sum(v for _, v, _, _ in places) == e, "wrong local valuation sum")
    return places


def prepare(factors, profile):
    """Return a test of signed phase terms for the energy 18-sum d_i e_(2^i).

    Supply 26 coefficients in that order and the verified factors of its
    ODD norm, after the affine support and local phase tests. Multiple
    candidates reuse the same local data.
    """
    if len(profile) != 26 or any(q % P not in (1, P-1) or e < 1 for q, e in factors.items()):
        raise ValueError("expected an odd affine norm and 26 energy coefficients")
    split = [(q, v) for q, v in factors.items() if q % 3 == 1]
    cache = {}

    def test(terms):
        used = {}
        for q, j, t in terms:
            if q not in factors or q % P != 1 or not 1 <= j <= 26 or not t:
                raise ValueError("invalid phase term")
            by_index = used.setdefault(q, {})
            if j in by_index:
                raise ValueError("repeated phase term")
            by_index[j] = abs(t)
        states = {(0, 0)}
        for q, exponent in split:
            at_q = used.get(q, {})
            occupied = sum(at_q.values())
            need(occupied <= exponent, "phase exceeds local norm")
            if occupied == exponent:
                continue
            if q not in cache:
                cache[q] = local_rows(q, exponent, profile)
            assigned = 0
            for j, v, c1, c2 in cache[q]:
                magnitude = at_q.get(j, 0)
                assigned += magnitude
                cap = v-magnitude
                need(cap >= 0, "phase at wrong place")
                if cap and (c1 or c2):
                    states = {((x+t*c1) % P, (y+t*c2) % P)
                              for x, y in states for t in range(-cap, cap+1, 2)}
            need(assigned == occupied, "phase location outside the energy")
        return (0, 0) in states
    return test


def possible(factors, profile, terms):
    return prepare(factors, profile)(terms)


def controls():
    from binary import compatible, matches, verify_word
    from real_pair import mate_norm

    primary_units()
    for q, expected in ((211, (34, 36)), (3181, (19, 27)), (3499, (17, 18))):
        need(prime_data(q)[0] == expected, "residue-symbol control")
    need((34*36*(pow(2, -24, P)-pow(2, -8, P))) % P, "independence")
    for q in (211, 3181):
        xs = lifted_traces(prime_data(q)[1], q, 3)
        need(all((xs[i]-xs[P-i]) % q**3 == 0 for i in range(1, P)), "lifted inversion")

    # Members of these exact partitions have real autocorrelation at all lags.
    records = (
        (8871409568729215, 108003702804864, (), {9984489651367360184593177: 1}),
        (7100096336389927, 1836564527618136, (), {211: 1, 13634311267: 1, 370777577573743: 1}),
        (379338089137430, 1724147856073321, ((2965351, 12, 1),),
         {125929: 1, 2965351: 1, 26216219592437923: 1}),
    )
    for e, f, terms, factors in records:
        masks = (e, f, ((1<<P)-1)^e^f)
        d = [(17-sum(matches(w, s) for w in masks))//2 for s in LAGS]
        verify_word(masks, d)
        need(mate_norm(d) == prod(q**v for q, v in factors.items())
             and all(fmpz(q).is_prime() for q in factors), "real-word norm")
        if terms:
            lists = compatible(terms)
            need(lists is not None and e in lists[0] and all(w in lists[1] for w in masks[1:]),
                 "real-word phase")
        else:
            need(all(((w >> j ^ w >> (-j % P)) & 1) == 0 for w in masks for j in range(P)),
                 "reflection check")
        need(possible(factors, d, terms), "real word rejected")
    d = [1, 0, 0, -1, 0, 1, -1, 1, -1, 1, -1, 0, 1]
    factors = {107: 2, 253447: 1, 31068811: 1, 690434477615671: 1}
    terms = ((107, 15, 1), (107, 7, -1), (253447, 13, -1))
    from angular53 import possible as quadratic_test
    profile = d+[-x for x in d]
    need(mate_norm(profile) == prod(q**v for q, v in factors.items())
         and all(fmpz(q).is_prime() for q in factors), "negative control norm")
    need(quadratic_test(factors, 107**2*253447) and not possible(factors, profile, terms),
         "negative Kummer control")
    print("two primary units, two independent characters, two trace lifts, three real words"
          " and an excluded divisor checked")


def sample(path, count):
    import json
    from itertools import islice
    from time import process_time
    from angular53 import possible as quadratic_test
    from real_pair import mate_norm

    profiles = accepted_profiles = before = after = 0
    before_primes, after_primes = set(), set()
    cpu = 0.0
    with open(path, encoding="ascii") as src:
        for line in islice(src, count):
            row = json.loads(line)
            if isinstance(row, dict):
                break
            _, d, options = row
            profile = d+[-x for x in d]
            n = mate_norm(profile)
            factors = {int(q): int(v) for q, v in fmpz(n).factor()}
            need(prod(q**v for q, v in factors.items()) == n and
                 all(fmpz(q).is_prime() for q in factors), "sample factorization")
            test = prepare(factors, profile)
            hit = False
            for terms in options:
                denominator = prod(q**abs(t) for q, j, t in terms)
                if not quadratic_test(factors, denominator):
                    continue
                before += 1
                primes = {q for q, _, _ in terms}
                before_primes.update(primes)
                start = process_time()
                passed = test(terms)
                cpu += process_time()-start
                if passed:
                    after += 1
                    after_primes.update(primes)
                    hit = True
            profiles += 1
            accepted_profiles += hit
    print("input profiles", profiles, "Kummer survivors", accepted_profiles,
          "patterns", before, "->", after, "support primes", len(before_primes), "->",
          len(after_primes), "filter CPU seconds", round(cpu, 3))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", help="optional odd phase-pattern JSONL stream")
    parser.add_argument("--count", type=int, default=2000)
    args = parser.parse_args()
    controls()
    if args.sample:
        sample(args.sample, args.count)
