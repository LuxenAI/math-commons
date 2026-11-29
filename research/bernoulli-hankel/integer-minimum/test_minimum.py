"""Independent checks of the integer threshold and the graded polynomial."""
import argparse
from fractions import Fraction
import importlib.util
from itertools import combinations
from math import comb
from pathlib import Path


def determinant(matrix):
    a = [[Fraction(x) for x in row] for row in matrix]
    result = Fraction(1)
    for i in range(len(a)):
        pivot = next((j for j in range(i,len(a)) if a[j][i]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            result = -result
        value = a[i][i]
        result *= value
        for j in range(i+1,len(a)):
            scale = a[j][i]/value
            for k in range(i+1,len(a)):
                a[j][k] -= scale*a[i][k]
    return result


def bernoulli_at(m, order):
    # Divide exp(m z) by (exp(z)-1)/z in exponential generating coordinates.
    values = []
    for n in range(order+1):
        values.append(Fraction(m**n) - sum(
            Fraction(comb(n,j), n-j+1)*value for j,value in enumerate(values)))
    return values


def test_small(module):
    for d in range(7):
        n = d+1
        _, update = module.update_matrix(d)
        base, coefficients = module.graded_polynomial(update)
        suffix = module.suffix_signs(update)
        candidates = []
        for m in range(n+1):
            values = bernoulli_at(m, 2*d+1)
            roots = [values[i+1]/(i+1) for i in range(2*d+1)]
            gram = [[roots[i+j] for j in range(n)] for i in range(n)]
            direct = determinant(gram)
            assert direct != 0
            assert suffix[m] == (1 if direct > 0 else -1)
            assert suffix[m] * coefficients[m] > 0
            if all(determinant([row[:k] for row in gram[:k]]) > 0
                   for k in range(1,n+1)):
                candidates.append(m)
        assert module.minimum(d) == module.minimum_from_signs(suffix) == min(candidates)
        for m in range(n+1):
            expected = sum(determinant([[update[i][j] for j in choice] for i in choice])
                           *base**sum(choice) for choice in combinations(range(n),n-m))
            assert expected == coefficients[m]


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=here.parent/"threshold"/"staircase_220.txt")
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("minimum", here/"minimum.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    test_small(module)
    print("Direct Bernoulli positive definiteness, every determinant sign, and all principal-minor coefficients passed through degree 6.")
    table = {}
    for line in args.table.read_text().splitlines():
        fields = line.split()
        if fields:
            table[int(fields[0])] = int(fields[1])
    for d in range(36):
        assert module.minimum(d) == table[d], d
    assert (table[2], table[13], table[24], table[35]) == (3, 11, 20, 30)
    assert table[35]-table[24] - (table[13]-table[2]) == 2
    print("All 36 integer thresholds match the archived independent staircase; two 11-degree increments differ by two.")


if __name__ == "__main__":
    main()
