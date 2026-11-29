"""Verify the eight-root example and its multiple-packet orbit bounds."""

from pathlib import Path
import runpy


def main():
    previous = Path(__file__).resolve().parents[1] / "seven-root/check.py"
    helpers = runpy.run_path(str(previous))
    n = 1820
    # i times the seventh period, minus i times the fifth-root pair.
    exponents = [n // 4 + j * (n // 7) for j in (1, 2, 4)]
    exponents += [3 * (n // 4) + j * (n // 5) for j in (-1, 1)]
    # The three elements of the order-three subgroup modulo thirteen.
    exponents += [j * (n // 13) for j in (1, 3, 9)]
    helpers["check_case"](n, exponents, 36)

    bounds = {1: 1, 2: 2, 3: 4, 4: 6, 5: 12, 6: 12, 7: 24}
    rows = helpers["orbit_rows"](8, bounds)
    assert len(rows) == 21
    assert {p: v for p, v in rows.items() if v > 36} == {(3, 5): 48}
    assert max(v for p, v in rows.items() if p != (3, 5)) == 36
    for partition, bound in rows.items():
        print(f"{'+'.join(map(str, reversed(partition)))}: {bound}")


if __name__ == "__main__":
    main()
