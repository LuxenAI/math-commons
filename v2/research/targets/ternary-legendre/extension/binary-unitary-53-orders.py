"""Verify exact orders of the seven weight-13 binary census representatives at 53."""
from collections import Counter
import math
from pathlib import Path
import runpy

FIELD = runpy.run_path(str(Path(__file__).with_name("binary-unitary-affine-color53-field.py")))
# Each entry is (least positive exponent giving a monomial, shift of that monomial).
CERTIFICATES = {
    81536280954894: (1266205, 6),
    796115423306754: (5, 0),
    97001837431075: (253241, 7),
    8976818252114: (1266205, 1),
    175925667430658: (253241, 3),
    738835574146: (1266205, 8),
    140808433329410: (1266205, 14),
}


def cyclic_product(a, b):
    result = 0
    sites = [j for j in range(53) if b & (1 << j)]
    for i in range(53):
        if a & (1 << i):
            for j in sites:
                result ^= 1 << ((i + j) % 53)
    return result


def cyclic_power(u, exponent):
    result = 1
    while exponent:
        if exponent & 1:
            result = cyclic_product(result, u)
        u = cyclic_product(u, u)
        exponent >>= 1
    return result


def main():
    need = FIELD["require"]
    FIELD["controls"]()
    units = FIELD["census_units"]()
    need(set(units) == set(CERTIFICATES), "support census")
    need(5 * 53 * 157 * 1613 == (1 << 26) + 1, "norm-one group order")
    totals = Counter()
    for u in units:
        d, shift = CERTIFICATES[u]
        primes = [q for q in (5, 157, 1613) if d % q == 0]
        need(math.prod(primes) == d, "projective order factorization")
        need(cyclic_power(u, d) == (1 << shift), "monomial power")
        lower_weights = {q: cyclic_power(u, d // q).bit_count() for q in primes}
        need(all(w > 1 for w in lower_weights.values()), "proper divisor gives a monomial")
        order = d * (53 if shift else 1)

        primitive = u ^ FIELD["PHI"] if u >> 52 else u
        log_u = FIELD["logarithm"](primitive)
        field_order = FIELD["ORDER"] // math.gcd(FIELD["ORDER"], log_u)
        need(field_order == order, "primitive-field order")
        orbit_size = 3 * 53 * len({FIELD["image"](u, s) for s in range(1, 53)})
        totals[d] += orbit_size
        print(f"mask={u} order={order} d={d} shift={shift} divisor_weights={lower_weights}")
    need(totals == {5: 636, 253241: 16536, 1266205: 33072}, "labeled census by order")
    print("Labeled units by order modulo monomials", dict(sorted(totals.items())))


if __name__ == "__main__":
    main()
