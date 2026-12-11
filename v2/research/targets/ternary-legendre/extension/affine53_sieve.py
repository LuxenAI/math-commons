"""Screen a stream of affine-53 energy norms against local phase constraints.

Records contain thirteen signed coefficients followed by the 16-byte unsigned
norm, little-endian. Output is a stream of profiles and possible phase terms.
An interval is exploratory until its profile coverage and outputs are pinned.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import prod
from multiprocessing import Pool
from pathlib import Path
from struct import unpack_from

from flint import fmpz

from factor53 import certified
from ideals53 import RATIO, places
from real_pair import mate_norm

P = 53
LOW = 317292557


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def verified_factors(n):
    need(n >= 1, "positive norm required")
    if n == 1:
        return {}
    if certified(n):
        return {n: 1}
    fs = Counter()
    for q,e in fmpz(n).factor():
        need(e >= 1, "invalid exponent")
        fs[int(q)] += int(e)
    need(prod(q**e for q,e in fs.items()) == n and all(map(certified, fs)),
         f"incomplete factorization of {n}")
    return dict(fs)


def rows(path):
    with path.open("rb") as src:
        while block := src.read(29*2048):
            need(len(block) % 29 == 0, "incomplete norm row")
            for pos in range(0, len(block), 29):
                d = unpack_from("13b", block, pos)
                n = int.from_bytes(block[pos+13:pos+29], "little")
                yield d, n


def screen(item):
    index, (d, n) = item
    profile = d+tuple(-x for x in d)
    need(0 < n <= 18**26 and n % P == P-1 and n % 12 == 7
         and sum(x*x for x in d) <= 79 and any(x % 2 for x in d), "invalid norm record")
    if index <= 10 or index % 100003 == 0:
        need(mate_norm(profile) == n, "norm determinant disagreement")
    factors = verified_factors(n)
    if any(q % P not in (1, P-1) for q in factors):
        return "residue", None
    if any(q % 159 == 158 and v % 2 for q, v in factors.items()):
        return "inert", None
    forced = prod(q**v for q, v in factors.items() if q % 3 == 2)
    if n < forced*RATIO:
        return "common ideal", None
    eligible = sorted(q for q, v in factors.items() if q % P == 1
                      and (q % 3 == 2 or n >= forced*q*RATIO))
    if prod(q**factors[q] for q in eligible) <= LOW:
        return "denominator", None
    active = [place for q in eligible for place in places(q, factors[q], profile)]
    choices = [range(-v, v+1, 2 if q % 3 == 2 else 1) for q, j, v in active]
    kept = []
    for values in product(*choices):
        terms = [(q, j, t) for (q, j, v), t in zip(active, values) if t]
        if not terms or terms[0][-1] < 0:
            continue
        r = prod(q**abs(t) for q, j, t in terms)
        extra = prod(q**abs(t) for q, j, t in terms if q % 3 != 2)
        if r > LOW and r % 3 == 1 and n >= forced*extra*RATIO:
            kept.append(terms)
    return ("survives", (index, d, kept)) if kept else ("allocation", None)


def run(path, output, jobs):
    raw_hash = sha256()
    with path.open("rb") as src:
        while chunk := src.read(1024**2):
            raw_hash.update(chunk)
    dig, counts = sha256(), Counter()
    patterns = total = 0
    with output.open("xb") as out, Pool(jobs) as pool:
        for name, result in pool.imap(screen, enumerate(rows(path), 1), chunksize=64):
            counts[name] += 1
            total += 1
            if result is not None:
                raw = (json.dumps(result)+"\n").encode("ascii")
                dig.update(raw)
                out.write(raw)
                patterns += len(result[2])
            if total % 50000 == 0:
                print(total, "checked", patterns, "patterns", flush=True)
        footer = dict(norms=raw_hash.hexdigest(), data=dig.hexdigest(),
                      counts=dict(counts), patterns=patterns, rows=total)
        out.write((json.dumps(footer, sort_keys=True)+"\n").encode("ascii"))
    print(json.dumps(footer, sort_keys=True), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("norms", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    run(a.norms, a.output, a.jobs)
