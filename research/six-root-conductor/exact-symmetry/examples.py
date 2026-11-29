"""Verify the fields of the displayed examples by exact cyclotomic traces."""
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evidence"))
from witness_trace import mobius


def check(name, modulus, terms, expected_degree, expected_deficiency):
    divisors = [d for d in range(1, modulus + 1) if modulus % d == 0]
    units = [u for u in range(modulus) if gcd(u, modulus) == 1]
    # Ramanujan sums give the traces of every root of unity in the ambient field.
    trace = [sum(d * mobius(modulus // d) for d in divisors if t % d == 0)
             for t in range(modulus)]

    def fixes(unit):
        difference = [(e, 1) for e in terms] + [(unit * e % modulus, -1) for e in terms]
        # Tr(z*conj(z)) is the sum of squared magnitudes of all conjugates.
        return sum(sign * other_sign * trace[(a - b) % modulus]
                   for a, sign in difference for b, other_sign in difference) == 0

    stabilizer = {u for u in units if fixes(u)}
    conductor = next(d for d in divisors
                     if all(u in stabilizer for u in units if (u - 1) % d == 0))
    degree = len(units) // len(stabilizer)
    deficiency = sum(gcd(i, conductor) == 1 for i in range(conductor)) // degree
    result = conductor, degree, deficiency
    if result != (modulus, expected_degree, expected_deficiency):
        raise ValueError((name, terms, result))
    print(name, *result)
    return stabilizer


def main():
    print("example conductor degree deficiency")
    seed = [5, 7, 45, 63, 125]
    check("five-term-component", 140, seed, 4, 12)
    check("5+1", 140, seed + [0], 4, 12)
    check("4+2", 420, [175, 165, 225, 345, 84, 336], 8, 12)
    check("4+1+1", 924, [385, 363, 495, 759, 84, 840], 20, 12)
    check("3+3", 420, [175, 189, 21, 60, 120, 240], 8, 12)
    check("3+1+1+1", 780, [325, 351, 39, 60, 180, 540], 16, 12)
    exponents = [2 * e + 135 for e in (5, 35, 42, 168, 54, 96)]
    stabilizer = check("single-coset", 420, exponents, 12, 8)
    if stabilizer != {1, 13, 97, 169, 251, 323, 407, 419}:
        raise ValueError(("single-coset stabilizer changed", stabilizer))


if __name__ == "__main__":
    main()
