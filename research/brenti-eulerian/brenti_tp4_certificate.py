"""Exact certificate for the order-four Eulerian minor proof. Standard Python 3.8+."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, factorial
import argparse


def multiply(a, b):
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return result


@lru_cache(maxsize=None)
def seed(parameters):
    coefficients = [1]
    for value in parameters:
        coefficients = multiply(coefficients, [1, value])
    return coefficients


def eulerian_step(coefficients):
    n = len(coefficients) - 1
    return [
        (k + 1) * current + (n + 2 - k) * previous
        for k, (current, previous) in enumerate(
            zip(coefficients + [0], [0] + coefficients)
        )
    ]


@lru_cache(maxsize=None)
def iterates(parameters):
    rows = [seed(parameters)]
    for _ in range(3):
        rows.append(eulerian_step(rows[-1]))
    return rows


def four_minors(rows, columns, width):
    a, b, c, d = (row + [0] * (width - len(row)) for row in rows)
    pairs = list(combinations(range(width), 2))
    ab = {(i, j): a[i]*b[j] - a[j]*b[i] for i, j in pairs}
    cd = {(i, j): c[i]*d[j] - c[j]*d[i] for i, j in pairs}
    return [
        ab[i,j]*cd[k,l] - ab[i,k]*cd[j,l] + ab[i,l]*cd[j,k]
        + ab[j,k]*cd[i,l] - ab[j,l]*cd[i,k] + ab[k,l]*cd[i,j]
        for i, j, k, l in columns
    ]


def local_values(parameters, columns):
    """Subset Möbius sum. Equal interpolation arguments can be counted together."""
    width = len(parameters) + 4
    counts = sorted(Counter(parameters).items())
    sums = [0] * len(columns)
    for chosen in product(*(range(count + 1) for _, count in counts)):
        active, passive = [], []
        multiplicity = 1
        for (value, count), used in zip(counts, chosen):
            active.extend([value] * used)
            passive.extend([value] * (count - used))
            multiplicity *= comb(count, used)
        if len(passive) % 2:
            multiplicity = -multiplicity
        rows = [multiply(p, seed(tuple(passive))) for p in iterates(tuple(active))]
        for i, minor in enumerate(four_minors(rows, columns, width)):
            sums[i] += multiplicity * minor
    return sums


def interpolation_weights():
    # Row e of this matrix extracts 24 times the x^e coefficient
    # from evaluations at x=0,1,2,3,4.
    polynomials = []
    for j in range(5):
        numerator, denominator = [24], 1
        for k in range(5):
            if k != j:
                numerator = multiply(numerator, [-k, 1])
                denominator *= j-k
        assert all(value % denominator == 0 for value in numerator)
        polynomials.append([value // denominator for value in numerator])
    weights = list(zip(*polynomials))
    for e, row in enumerate(weights):
        for degree in range(5):
            assert sum(w * k**degree for k, w in enumerate(row)) == 24 * (degree == e)
    return weights


def coefficient_table(m, columns):
    # Both the values and polynomial are symmetric. During interpolation,
    # exponent slots and evaluation slots are separately interchangeable.
    nodes = range(5)
    table = {
        parameters: local_values(parameters, columns)
        for parameters in combinations_with_replacement(nodes, m)
    }
    weights = interpolation_weights()
    for step in range(1, m + 1):
        next_table = {}
        for exponents in combinations_with_replacement(nodes, step):
            for values in combinations_with_replacement(nodes, m - step):
                vectors = [
                    table[exponents[:-1] + tuple(sorted((j,) + values))]
                    for j in nodes
                ]
                next_table[exponents + values] = [
                    sum(w * v for w, v in zip(weights[exponents[-1]], vv))
                    for vv in zip(*vectors)
                ]
        table = next_table
    scale = 24**m
    for exponents, vector in table.items():
        assert all(v % scale == 0 for v in vector)
        table[exponents] = [v // scale for v in vector]
    return table


def orbit_size(exponents):
    size = factorial(len(exponents))
    for copies in Counter(exponents).values():
        size //= factorial(copies)
    return size


def dominates(stronger, weaker):
    # Increasing order, so dominance means smaller sums at the low end.
    return sum(stronger) == sum(weaker) and all(
        sum(stronger[:i]) <= sum(weaker[:i]) for i in range(1, len(weaker))
    )


def certify(m, show_witnesses):
    columns = list(combinations(range(m + 4), 4))
    table = coefficient_table(m, columns)
    positive = negative = active = transfers = 0
    for j, indices in enumerate(columns):
        by_degree = defaultdict(list)
        for exponents, vector in table.items():
            coeff = vector[j]
            assert not coeff or max(indices) <= 6
            if coeff:
                positive += coeff > 0
                negative += coeff < 0
                by_degree[sum(exponents)].append([exponents, coeff * orbit_size(exponents)])
        active += bool(by_degree)
        for terms in by_degree.values():
            donors = [t for t in terms if t[1] > 0]
            for demand in [t for t in terms if t[1] < 0]:
                for donor in donors:
                    if donor[1] == 0 or not dominates(donor[0], demand[0]):
                        continue
                    amount = min(donor[1], -demand[1])
                    donor[1] -= amount
                    demand[1] += amount
                    transfers += 1
                    if show_witnesses:
                        print("  transfer", m, indices, donor[0], demand[0], amount)
                    if demand[1] == 0:
                        break
                assert demand[1] == 0, (m, indices, demand)
            assert all(mass >= 0 for _, mass in terms)
    if m == 0:
        assert columns == [(0, 1, 2, 3)] and table == {(): [1]}
    return len(columns), active, positive, negative, transfers


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witnesses", action="store_true", help="print Muirhead transfers")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print("roots  column_sets  nonzero_polynomials  positive_orbits  negative_orbits  transfers")
    for m in range(7):
        print(m, *certify(m, args.witnesses))
