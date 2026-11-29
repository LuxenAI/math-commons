"""Exact ten-root witness, packet ceilings and small Galois group checks."""

from collections import deque
from math import gcd
from pathlib import Path
import runpy


def units(n):
    return [a for a in range(1, n) if gcd(a, n) == 1]


def tail_subgroups():
    """Enumerate the unit subgroups at 105 by adjoining one cyclic factor."""
    n = 105
    group = units(n)
    trivial = frozenset({1})
    seen = {trivial}
    todo = deque([trivial])
    while todo:
        subgroup = todo.popleft()
        for generator in group:
            if generator in subgroup:
                continue
            bigger = set(subgroup)
            x = generator
            while x not in subgroup:
                bigger.update(x * a % n for a in subgroup)
                x = x * generator % n
            bigger = frozenset(bigger)
            if bigger not in seen:
                seen.add(bigger)
                todo.append(bigger)
    return seen


def check_groups():
    sizes = [d for d in range(73, 481) if 480 % d == 0]
    assert sizes == [80, 96, 120, 160, 240, 480]
    hall = [u for u in units(1155) if pow(u, 96, 1155) == 1]
    assert len(hall) == 96
    assert {u % 11 for u in hall} == {1, 10}
    assert {u % 105 for u in hall} == set(units(105))
    groups = [s for s in tail_subgroups() if len(s) > 14]
    assert {len(s) for s in groups} == {16, 24, 48}
    for s in groups:
        if len(s) == 16:
            assert set(s) == {u for u in units(105) if u % 7 in (1, 6)}
        elif len(s) == 24:
            kernel = {u for u in s if u % 15 == 1}
            assert len(kernel) in (3, 6)
            if len(kernel) == 3:
                assert {u % 15 for u in s} == set(units(15))
    print("Large ambient orders:", sizes)
    print("Subgroups at 105 above order 14:", {d: sum(len(s) == d for s in groups) for d in (16, 24, 48)})


def check_witness(field_type):
    n = 1820
    # The same eight exponents used in the eight-root proof.
    a_terms = [n // 4 + j * (n // 7) for j in (1, 2, 4)]
    a_terms += [3 * (n // 4) + j * (n // 5) for j in (-1, 1)]
    a_terms += [j * (n // 13) for j in (1, 3, 9)]
    b_terms = [1, 22]
    a_field, b_field = field_type(n), field_type(23)
    assert a_field.conductor_and_index(a_terms) == (n, 36)
    assert b_field.conductor_and_index(b_terms) == (23, 2)
    a_values = {u: a_field.value(a_terms, u) for u in a_field.units}
    b_values = {u: b_field.value(b_terms, u) for u in b_field.units}

    def value(u):
        # Coprime conductors make a tensor power basis; the two constants coincide.
        a, b = a_values[u % n], b_values[u % 23]
        return (a[0] + b[0],) + a[1:] + b[1:]

    conductor = n * 23
    group = units(conductor)
    reference = value(1)
    fixed = {u for u in group if value(u) == reference}
    degree = len({value(u) for u in group})
    assert (len(group), len(fixed), degree) == (12672, 72, 176)
    for d in range(1, conductor):
        if conductor % d == 0:
            assert any((u - 1) % d == 0 and u not in fixed for u in group)

    primorial = 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19
    a_classes = {a * 23 * primorial % conductor for a in a_terms}
    b_classes = {b * n * primorial % conductor for b in b_terms}
    assert len(b_classes) == 2 and a_classes.isdisjoint(b_classes)
    print(f"10 terms, conductor {conductor}, degree {degree}, index {len(fixed)}")


def main():
    base = Path(__file__).resolve().parents[1]
    field_type = runpy.run_path(str(base / "reviews/universal-bound/check.py"))["Field"]
    orbit_rows = runpy.run_path(str(base / "seven-root/check.py"))["orbit_rows"]
    check_witness(field_type)
    check_groups()
    bounds = dict(enumerate((0, 1, 2, 4, 6, 12, 12, 24, 36, 48)))
    rows = orbit_rows(10, bounds)
    exceptions = {p: v for p, v in rows.items() if v > 72}
    assert len(rows) == 41
    assert exceptions == {(1, 1, 3, 5): 96, (2, 3, 5): 96, (3, 3, 4): 96, (3, 7): 96, (5, 5): 144}
    assert {p for p, v in orbit_rows(7, bounds).items() if v > 18} == {(1, 1, 5), (2, 5), (3, 4)}
    assert {p for p, v in orbit_rows(5, bounds).items() if v == 8} == {(2, 3), (1, 1, 3)}
    print("41 split partitions; exceptions before refinement:", exceptions)


if __name__ == "__main__":
    main()
