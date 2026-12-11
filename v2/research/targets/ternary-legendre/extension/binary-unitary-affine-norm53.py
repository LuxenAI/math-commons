"""Check binary mask norms for affine slopes of orders 13, 26 and 52 at 53."""
from collections import Counter
from math import gcd
from pathlib import Path
import runpy

ORDERS = runpy.run_path(str(Path(__file__).with_name("binary-unitary-53-orders.py")))
FIELD = ORDERS["FIELD"]
multiply, power = ORDERS["cyclic_product"], ORDERS["cyclic_power"]
dilate, require = FIELD["image"], FIELD["require"]
P = 53
FULL = (1 << P) - 1
QR = sum(1 << j for j in {i*i % P for i in range(1, P)})
NQR = FULL ^ QR ^ 1
NORM_ORDER = (1 << 26) + 1


def difference_parities(mask):
    """Toggle the bit of each ordered difference, including zero."""
    out = 0
    occupied = [j for j in range(P) if mask & (1 << j)]
    for i in occupied:
        for j in occupied:
            out ^= 1 << ((i-j) % P)
    return out


def planted_controls():
    # Each seed is fixed by D_16. For A = V*seed, the associated quotient
    # is U = D_16(V)*V^*. A binary unitary V preserves the autocorrelation.
    v = 81536280954894
    for exponent, seed, weight, norm in ((297, 1, 17, 1), (61, QR, 18, NQR),
                                         (121, NQR, 18, QR)):
        unit = power(v, exponent)
        a = multiply(unit, seed)
        u = multiply(dilate(unit, 16), dilate(unit, -1))
        require(a.bit_count() == weight and difference_parities(a) == norm,
                "planted norm or weight")
        require(u.bit_count() > 1 and difference_parities(u) == 1 and
                multiply(u, a) == dilate(a, 16) != a, "planted affine correspondence")
        require(power(u, NORM_ORDER // 5) == 1, "planted quotient order")


def main():
    planted_controls()
    counts = Counter()
    order13 = Counter()
    for u in FIELD["census_units"]():
        log_u = FIELD["logarithm"](u ^ FULL if u >> 52 else u)
        prime_to_five = power(u, NORM_ORDER // 5) == 1
        for e in range(1, 52):
            order = 52 // gcd(e, 52)
            if order not in (13, 26, 52):
                continue
            slope = pow(2, e, P)
            space = FIELD["solutions"](e, log_u)
            if order == 13:
                require((len(space) > 1) == prime_to_five, "order-13 primitive solvability")
                order13[prime_to_five] += 1
            for x in space:
                for a in (x, x ^ FULL):
                    weight = a.bit_count()
                    if weight not in (17, 18):
                        continue
                    b = dilate(a, slope)
                    norm = difference_parities(a)
                    require(b == multiply(u, a) and difference_parities(b) == norm,
                            "mask correspondence")
                    require((weight == 17 and norm == 1) or
                            (weight == 18 and order != 52 and norm in (QR, NQR)),
                            "mask norm")
                    counts[order, norm] += 1
    require(counts == {(13, 1): 2, (13, QR): 6, (13, NQR): 8, (26, 1): 2,
                       (26, QR): 2, (26, NQR): 2, (52, 1): 6}, "long-slope census")
    require(order13 == {False: 60, True: 24}, "systems of order 13")
    for order in (13, 26, 52):
        print(f"multiplier order {order}: 1, QR, nonresidues =",
              tuple(counts[order, mask] for mask in (1, QR, NQR)))
    print("Three planted nonmonomial cases passed.")


if __name__ == "__main__":
    main()
