"""Exact checks for Brenti's monotonicity conjecture in a leading square."""
from argparse import ArgumentParser
from itertools import permutations
from math import prod


def triangle(last):
    rows = [[1]]
    for n in range(1, last + 1):
        prev = [0] + rows[-1] + [0]
        rows.append([(k + 1) * prev[k + 1] + (n - k + 1) * prev[k]
                     for k in range(n + 1)])
    return rows


def entry(layer, row, col):
    return layer[row][col] if col <= row else 0


def direct(rows, i, j, order):
    total = 0
    for p in permutations(range(order)):
        sign = (-1) ** sum(a > b for t, a in enumerate(p) for b in p[t + 1:])
        total += sign * prod(entry(rows, i + t, j + col) for t, col in enumerate(p))
    return total


def verify(last):
    rows = triangle(last)
    current = rows
    smaller = None
    comparisons = 0
    strict = 0
    positive = 0
    for order in range(1, last + 2):
        for i, row in enumerate(current):
            for j, value in enumerate(row):
                if value <= 0:
                    raise ArithmeticError(("positivity", i, j, order))
                positive += 1
                if i + 1 < len(current):
                    following = current[i + 1][j]
                    if following < value:
                        raise ArithmeticError(("monotonicity", i, j, order))
                    comparisons += 1
                    strict += (following > value)
                if i + order <= 8 and order <= 5 and value != direct(rows, i, j, order):
                    raise ArithmeticError(("direct determinant", i, j, order))
        following_layer = []
        for i in range(len(current) - 1):
            line = []
            for j in range(i + 1):
                numerator = current[i][j] * current[i + 1][j + 1]
                numerator -= entry(current, i, j + 1) * current[i + 1][j]
                denominator = 1 if order == 1 else smaller[i + 1][j + 1]
                value, remainder = divmod(numerator, denominator)
                if remainder:
                    raise ArithmeticError(("inexact condensation", i, j, order))
                line.append(value)
            following_layer.append(line)
        smaller, current = current, following_layer
    print(f"last index {last}, positive admissible solids {positive}, "
          f"admissible row comparisons {comparisons}, strict {strict}, "
          f"equal {comparisons - strict}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("last", type=int, nargs="?", default=128)
    last = parser.parse_args().last
    if last < 0:
        parser.error("the last index must be nonnegative")
    verify(last)
