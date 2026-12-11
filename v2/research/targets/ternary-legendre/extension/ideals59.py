"""Check 59-point norm factors and screen signed valuations modulo 3 and 59.

The input is the complete raw grid and all factor files for the requested
interval. Output is a stream of ordered candidates and a coverage footer.
A proper subinterval can never be used as a full-search certificate.
"""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import file_digest, sha256
from itertools import islice, product
import json
from math import prod
from pathlib import Path

from characters59 import CHI, P, FREQ, cheap, root
from factor53 import certified
from factor59 import BLOCK, filename, norm

DEN = 16049063
RATIO = 646016307
ROWS = 7420209
BLOCKS = (ROWS+BLOCK-1)//BLOCK
GRID = "9c981771a1e89bfda6d179ae25918a18bf1791a76c4954fa9a97e4b0a3ace25c"
END = (b"# norms 11396250 2498738 1477303 40 7420209\n"
       b"# grid 59 10015005 345345 31902280410 5257971004 11396250\n")


@lru_cache(maxsize=8192)
def weights(q, e):
    z = root(q)
    modulus = q**e
    if e > 1:
        z = pow(z, q**(e-1), modulus)
        if z % q != root(q) or pow(z, P, modulus) != 1:
            raise ArithmeticError("failed to lift a root")
    powers = [pow(z, j, modulus) for j in range(P)]
    coeff = [powers[i]+powers[-i] for i in FREQ[:29]]
    return coeff+coeff


def places(q, e, profile):
    # Multiplication by 2 rotates the 29 real embeddings.
    w = weights(q, e)
    remaining = e
    for i, j in enumerate(FREQ[:29]):
        value = 20-sum(map(int.__mul__, profile, w[i:i+29]))
        if value % q:
            continue
        power = 1
        while power < e and value % (q**(power+1)) == 0:
            power += 1
        yield q, min(j, P-j), power
        remaining -= power
        if not remaining:
            return
    raise ArithmeticError(f"inconsistent valuations for {q}")


def pattern_list(n, forced, split, profile):
    active = [place for q, e in split.items() for place in places(q, e, profile)]
    choices = [range(-e, e+1, 2 if q % 3 == 2 else 1) for q, j, e in active]
    for values in product(*choices):
        terms = [(q, j, t) for (q, j, e), t in zip(active, values) if t]
        if not terms or terms[0][2] < 0:
            continue
        extra = prod(q**abs(t) for q, j, t in terms if q % 3 != 2)
        if n < forced*extra*RATIO:
            continue
        if extra*prod(q**abs(t) for q, j, t in terms if q % 3 == 2) >= DEN:
            yield terms


def screen(n, factors, row, stats):
    forced = 1
    for q, e in factors.items():
        if q % P not in (1, P-1):
            return "residue"
        if q % 3 == 2:
            if q % P == P-1 and e % 2:
                return "odd inert"
            forced *= q**e
    if n < forced*RATIO:
        return "forced bound"
    split = {q: e for q, e in factors.items() if q % P == 1
             and (q % 3 == 2 or n >= forced*q*RATIO)}
    if not split:
        return "no eligible split"
    if prod(q**e for q, e in split.items()) < DEN:
        return "small denominator"
    profile = list(map(int, row.split()[2:]))
    if len(profile) != 29 or sum(profile):
        raise ValueError("invalid match profile")
    candidates = []
    tested = 0
    for terms in pattern_list(n, forced, split, profile):
        tested += 1
        if sum(t*CHI[j][0]*cheap(q)[0] for q, j, t in terms) % 3:
            continue
        stats["pass3"] += 1
        if sum(t*CHI[j][1]*cheap(q)[1] for q, j, t in terms) % P:
            continue
        candidates.append(terms)
    stats["tested"] += tested
    stats["pass59"] += len(candidates)
    if not tested:
        return "local bound"
    if not candidates:
        return "character"
    return [profile, candidates]


def run(grid, directory, dest, start, stop):
    with grid.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != GRID:
            raise ValueError("incomplete or changed grid")
    first, last = start*BLOCK, min(ROWS, stop*BLOCK)
    counts, stats = Counter(), Counter(tested=0, pass3=0, pass59=0)
    factors_hash, data_hash = sha256(), sha256()
    with grid.open("rb") as source, dest.open("xb") as out:
        for _ in islice(source, first):
            pass
        index = first
        for block in range(start, stop):
            rows = islice(source, min(ROWS-index, BLOCK))
            with filename(directory, block).open("rb") as fs:
                for row, raw in zip(rows, fs, strict=True):
                    index += 1
                    n = norm(row)
                    factors_hash.update(raw)
                    factors = list(map(int, raw.split()))
                    if (prod(factors) != n or factors != sorted(factors)
                            or not all(map(certified, factors))):
                        raise ArithmeticError(f"bad factor list at {index}")
                    result = screen(n, Counter(factors), row, stats)
                    if isinstance(result, str):
                        counts[result] += 1
                    else:
                        counts["survives"] += 1
                        line = (json.dumps([index, *result])+"\n").encode("ascii")
                        out.write(line)
                        data_hash.update(line)
            if index != min(ROWS, (block+1)*BLOCK):
                raise ArithmeticError("incomplete factor block")
            print(block, index, dict(counts), dict(stats), flush=True)
        if index != last or sum(counts.values()) != last-first:
            raise ArithmeticError("wrong assignment count")
        if last == ROWS and source.read() != END:
            raise ArithmeticError("wrong grid footer")
        summary = dict(start=first, stop=last, rows=dict(counts), patterns=dict(stats),
                       factors=factors_hash.hexdigest(), data=data_hash.hexdigest())
        footer = json.dumps(summary, sort_keys=True)
        out.write((footer+"\n").encode("ascii"))
        print("full" if first == 0 and last == ROWS else "partial", footer, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grid", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--blocks", type=int, default=BLOCKS)
    args = parser.parse_args()
    if not 0 <= args.start < BLOCKS or args.blocks < 1:
        parser.error("invalid interval")
    run(args.grid, args.directory, args.dest, args.start, min(args.start+args.blocks, BLOCKS))
