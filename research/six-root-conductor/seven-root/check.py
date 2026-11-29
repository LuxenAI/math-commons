"""Check the seven-root witness and the finitely many orbit partitions."""

from collections import Counter
from itertools import product
from math import prod
from pathlib import Path
import runpy


def check_case(n, exponents, expected_index):
    source = Path(__file__).resolve().parents[1] / "reviews/universal-bound/check.py"
    field = runpy.run_path(str(source))["Field"](n)
    conductor, index = field.conductor_and_index(exponents)
    degree = len({field.value(exponents, unit=u) for u in field.units})
    assert conductor == n and index == expected_index
    assert degree * index == len(field.units)
    print(f"presentation terms={len(exponents)}, conductor={n}, degree={degree}, index={index}")


def partitions(total, low=1):
    if total == 0:
        yield ()
    for part in range(low, total + 1):
        for rest in partitions(total - part, part):
            yield (part,) + rest


def orbit_rows(k, bounds):
    rows = {}
    for packet_sizes in partitions(k):
        if len(packet_sizes) < 2:
            continue
        types = sorted(Counter(packet_sizes).items())
        choices = (partitions(count) for _, count in types)
        rows[packet_sizes] = max(
            prod(r * bounds[s] for (s, _), orbit_sizes in zip(types, grouping) for r in orbit_sizes)
            for grouping in product(*choices)
        )
    return rows


if __name__ == "__main__":
    check_case(1540, [55, 77, 495, 693, 1375, 140, 1400], 24)
    rows = orbit_rows(7, {1: 1, 2: 2, 3: 4, 4: 6, 5: 12, 6: 12})
    assert len(rows) == 14 and max(rows.values()) == 24
    print(rows)
