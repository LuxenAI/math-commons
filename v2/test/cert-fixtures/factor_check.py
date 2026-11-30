"""Check a claimed prime factorisation. Data: {"n": N, "factors": [p1, p2, ...]}.

Exact integer arithmetic only. The last stdout line is the JSON verdict; exit 0 iff it holds.
"""
import json
import sys
from math import isqrt, prod


def is_prime(p):
    if p < 2:
        return False
    for d in range(2, isqrt(p) + 1):
        if p % d == 0:
            return False
    return True


def main(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    n, factors = data["n"], data["factors"]
    problems = []
    if not all(type(x) is int for x in [n, *factors]):
        problems.append("n and factors must be JSON integers")
    else:
        if prod(factors) != n:
            problems.append("the product of the factors is not n")
        composite = [p for p in factors if not is_prime(p)]
        if composite:
            problems.append(f"not prime: {composite}")
    ok = not problems
    checked = f"{n} = {' * '.join(map(str, factors))}, all prime" if ok else "; ".join(problems)
    print(json.dumps({"ok": ok, "checked": checked}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
