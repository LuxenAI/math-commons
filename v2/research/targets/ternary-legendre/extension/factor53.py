"""Factor the norm records from reflect.cpp -DCHECK_MATE_NORMS.

Use Python 3.12 and python-flint 0.9.0. The input is the complete stdout of
the C++ program on the certified 53-point grid. The output preserves every
assignment including duplicate norms, in input order. No unproved factors.
"""
import argparse
from functools import lru_cache
from math import prod
from multiprocessing import Pool
from pathlib import Path

from flint import fmpz


@lru_cache(maxsize=16384)
def certified(q):
    return q > 1 and bool(fmpz(q).is_prime())


def factor(n):
    factors = sorted(int(q) for q, e in fmpz(n).factor() for _ in range(e))
    if prod(factors) != n or not all(map(certified, factors)):
        raise ArithmeticError(f"factorization failed at {n}")
    return " ".join(map(str, factors)) + "\n"


def read_norms(source):
    if (source.readline().split() != "53 1562275 60115 1461395650 295804080 1254122".split()
            or source.readline().split() != "1254122 211286 197722 50 845114".split()):
        raise ValueError("wrong reflection coverage")
    count = 0
    for line in source:
        high, low = map(int, line.split())
        n = high * 2**64 + low
        if not (0 <= low < 2**64 and 1 < n <= 18**26 and n % 53 == 52):
            raise ValueError("invalid norm")
        count += 1
        yield n
    if count != 845114:
        raise ValueError(f"wrong norm count {count}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("norms", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with args.norms.open() as source, args.destination.open("x") as dest:
        with Pool(args.jobs) as pool:
            for index, line in enumerate(pool.imap(factor, read_norms(source), chunksize=128), 1):
                dest.write(line)
                if index % 50000 == 0 or index == 845114:
                    dest.flush()
                    print(index, "norms factored and checked", flush=True)


if __name__ == "__main__":
    main()
