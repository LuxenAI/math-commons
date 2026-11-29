"""Verify the conductor-4060 witness and enumerate the split packet bounds."""

from math import gcd
from pathlib import Path
import runpy


def check_witness(field_type):
    five = field_type(140)
    four = field_type(29)
    five_terms = (5, 7, 45, 63, 125)
    four_terms = (1, 12, 17, 28)
    assert set(four_terms) == {pow(12, j, 29) for j in range(4)}
    assert five.conductor_and_index(five_terms) == (140, 12)
    assert four.conductor_and_index(four_terms) == (29, 4)

    # In the product power basis only the two constant coordinates coincide.
    left = {u: five.value(five_terms, u) for u in five.units}
    right = {u: four.value(four_terms, u) for u in four.units}
    n = 140 * 29
    mann_product = 2 * 3 * 5 * 7 * 11 * 13 * 17
    first_exponents = [e * 29 for e in five_terms]
    second_exponents = [e * 140 for e in four_terms]
    # Two powers lie in one Mann coset exactly when their P-th powers agree.
    first_classes = {e * mann_product % n for e in first_exponents}
    second_classes = {e * mann_product % n for e in second_exponents}
    assert len(first_classes) == 1 and len(second_classes) == 4
    assert first_classes.isdisjoint(second_classes)
    conjugates = {}
    for u in range(n):
        if gcd(u, n) == 1:
            a, b = left[u % 140], right[u % 29]
            conjugates[u] = (a[0] + b[0],) + a[1:] + b[1:]
    fixed = {u for u, value in conjugates.items() if value == conjugates[1]}
    degree = len(set(conjugates.values()))
    assert (len(conjugates), len(fixed), degree) == (1344, 48, 28)
    for d in range(1, n):
        if n % d == 0:
            assert any(u % d == 1 % d and u not in fixed for u in conjugates)
    print(f"9 terms, conductor {n}, degree {degree}, index {len(fixed)}")


def main():
    base = Path(__file__).resolve().parents[1]
    field_type = runpy.run_path(str(base / "reviews/universal-bound/check.py"))["Field"]
    orbit_rows = runpy.run_path(str(base / "seven-root/check.py"))["orbit_rows"]
    check_witness(field_type)
    bounds = {1: 1, 2: 2, 3: 4, 4: 6, 5: 12, 6: 12, 7: 24, 8: 36}
    for size, limit in ((4, 4), (5, 8)):
        assert max(orbit_rows(size, bounds).values()) == limit
    rows = orbit_rows(9, bounds)
    assert len(rows) == 29
    assert {p: v for p, v in rows.items() if v > 48} == {(4, 5): 72, (3, 3, 3): 64}
    assert max(v for v in rows.values() if v <= 48) == 48
    for partition, bound in rows.items():
        print(f"{'+'.join(map(str, reversed(partition)))}: {bound}")


if __name__ == "__main__":
    main()
