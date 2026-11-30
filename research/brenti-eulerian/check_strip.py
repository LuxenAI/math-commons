"""Certify every solid in a fixed strip by outward rounding and an exact tail test."""
from argparse import ArgumentParser
from decimal import Context, Decimal, MAX_EMAX, MIN_EMIN, ROUND_CEILING, ROUND_FLOOR
from math import factorial

ZERO = (Decimal(0), Decimal(0))
ONE = (Decimal(1), Decimal(1))


def tail_start(width):
    # Bound the maximum column sum after interpolation in the Lagrange basis.
    numerator = 5 * width * (4 * width) ** (width - 1)
    denominator = factorial(width - 1)
    t = width
    while numerator * (t + width) * (width - 1) ** t >= denominator * width ** t:
        t *= 2
    return t


def check(width, precision):
    down = Context(prec=precision, rounding=ROUND_FLOOR, Emin=MIN_EMIN, Emax=MAX_EMAX)
    up = Context(prec=precision, rounding=ROUND_CEILING, Emin=MIN_EMIN, Emax=MAX_EMAX)
    cutoff = tail_start(width)
    # layers[s][j] encloses the order-s solid ending at the preceding row.
    previous = None
    comparisons = 0
    for n in range(cutoff + width - 1):
        current = [[], []]
        for j in range(min(n + 1, width)):
            if n == 0:
                value = ONE
            else:
                above = previous[1][j] if j < len(previous[1]) else ZERO
                left = previous[1][j - 1] if j else ZERO
                value = tuple(ctx.add(ctx.multiply(j + 1, above[h]),
                                      ctx.multiply(n - j + 1, left[h]))
                              for h, ctx in enumerate((down, up)))
            current[1].append(value)
        for s in range(2, min(n + 1, width) + 1):
            line = []
            for j in range(min(n - s + 2, width - s + 1)):
                nw = previous[s - 1][j]
                ne = previous[s - 1][j + 1] if j + 1 < len(previous[s - 1]) else ZERO
                sw, se = current[s - 1][j:j + 2]
                center = ONE if s == 2 else previous[s - 2][j + 1]
                lo = down.subtract(down.multiply(nw[0], se[0]), up.multiply(ne[1], sw[1]))
                hi = up.subtract(up.multiply(nw[1], se[1]), down.multiply(ne[0], sw[0]))
                if lo <= 0 or center[0] <= 0:
                    raise ArithmeticError(("unresolved sign", n, s, j))
                line.append((down.divide(lo, center[1]), up.divide(hi, center[0])))
            current.append(line)
        if previous:
            for s in range(1, len(previous)):
                for j, prior in enumerate(previous[s]):
                    lower, upper = current[s][j]
                    if not lower.is_finite() or not upper.is_finite() or lower < prior[1]:
                        raise ArithmeticError(("unresolved comparison", n, s, j))
                    if (s, j) != (1, 0) and lower == prior[1]:
                        raise ArithmeticError(("unresolved strictness", n, s, j))
                    comparisons += 1
        previous = current
    print(f"columns 0..{width - 1}, analytic tail t >= {cutoff}, "
          f"finite comparisons {comparisons}, precision {precision}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, nargs="?", default=16)
    parser.add_argument("--precision", type=int, default=160)
    args = parser.parse_args()
    if args.width < 2 or args.precision < 2:
        parser.error("width and precision must each be at least two")
    check(args.width, args.precision)
