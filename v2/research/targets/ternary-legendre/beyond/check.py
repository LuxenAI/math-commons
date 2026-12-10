"""Exact replay for lengths 41 and 119. Requires Python 3.8+, standard library."""
from collections import Counter
from math import gcd

A41 = "00101202201210022121111212200121022021010"
ALPHA = "0112122"
BETA = "*0010122002210100"  # The star denotes a zero complex entry.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def correlations(word, shift):
    """Coefficients of 1, omega, omega^2 before reduction."""
    counts = [0, 0, 0]
    for i, x in enumerate(word):
        y = word[(i + shift) % len(word)]
        if x != "*" and y != "*":
            counts[(int(x) - int(y)) % 3] += 1
    return tuple(counts)


def check(first, second):
    n = len(first)
    h = (n + 1) // 3
    for word in (first, second):
        require(Counter(word) == {"0": h - 1, "1": h, "2": h}, "composition")
    for shift in range(1, n):
        a = correlations(first, shift)
        b = correlations(second, shift)
        total = tuple(x + y for x, y in zip(a, b))
        require(total == (2*h - 2, 2*h, 2*h), (n, shift, total))


def word119():
    return "".join(
        "0" if j % 17 == 0 else str((int(ALPHA[j % 7]) + int(BETA[j % 17])) % 3)
        for j in range(119)
    )


def main():
    for t in range(1, 17):
        require(correlations(BETA, t) == (5, 5, 5), ("beta", t))
        require(BETA[t] == BETA[-t], ("reflection", t))
        require(sorted((BETA[t], BETA[3*t % 17]))[0] == "0" and
                BETA[t] != BETA[3*t % 17], ("cross term", t))
    for s in range(1, 7):
        rows = [correlations(ALPHA, t) for t in (s, 3*s)]
        require(sorted(rows) == [(2, 1, 4), (2, 4, 1)], ("alpha", s))
    for n, first in ((41, A41), (119, word119())):
        require(len(first) == n and gcd(3, n) == 1, "decimation")
        second = "".join(first[3*j % n] for j in range(n))
        check(first, second)
        print(f"Length {n} passed all {n-1} nonzero shifts")
        print(first, second, sep="\n")


if __name__ == "__main__":
    main()
