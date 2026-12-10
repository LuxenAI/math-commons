"""Exact certificate for a ternary Legendre pair at length 35. Python 3.8+."""
from collections import Counter

A = "00001200222202011102101112110222112"
B = "02111220202012011210100212100120221"


def counts(word, shift):
    row = [0, 0, 0]
    for j, digit in enumerate(word):
        row[(int(digit) - int(word[(j + shift) % len(word)])) % 3] += 1
    return tuple(row)


def check_pair(a, b):
    if not (len(a) == len(b) == 35 and set(a) == set(b) == set("012")):
        raise ValueError("expected two length-35 ternary words")
    for s in range(1, 35):
        total = tuple(x + y for x, y in zip(counts(a, s), counts(b, s)))
        if total != (22, 24, 24):
            raise ValueError(f"lag {s} failed with {total}")


def main():
    check_pair(A, B)
    if B != "".join(A[8*j % 35] for j in range(35)):
        raise ValueError("second word is not the claimed reindexing")
    if any(Counter(x) != {"0": 11, "1": 12, "2": 12} for x in (A, B)):
        raise ValueError("unexpected composition")
    high, low = {1, 6, 29, 34}, {8, 13, 22, 27}
    for s in range(1, 35):
        expected = (15, 10, 10) if s in high else (7, 14, 14) if s in low else (11, 12, 12)
        if counts(A, s) != expected:
            raise ValueError(f"first-word table failed at {s}")
    print("PASS: every nonzero lag from 1 to 34 has combined counts (22, 24, 24).")
    print("Each combined correlation is 22 + 24*(omega + omega^2) = -2.")
    try:
        check_pair("1" + A[1:], B)
    except ValueError:
        print("Negative control passed: a one-symbol alteration was rejected.")
    else:
        raise RuntimeError("negative control did not fail")


if __name__ == "__main__":
    main()
