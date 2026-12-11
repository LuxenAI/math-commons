"""Factor norm records in independent, replayable blocks for the 59-point search.

Run with Python 3.12 and python-flint 0.9.0. Each output block preserves all
norms in the grid's order. Only complete, verified blocks get a final name.
"""
import argparse
from hashlib import sha256
from itertools import islice
from math import isqrt, prod
from multiprocessing import Pool
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile

from flint import fmpz
from factor53 import certified, factor

BLOCK = 32768


def norm(raw):
    hi, lo, tail = raw.split(maxsplit=2)
    hi, lo = int(hi), int(lo)
    n = hi*2**64+lo
    if (not 0 <= lo < 2**64 or not 1 <= n <= 20**29 or n % 59 != 1
            or not raw.endswith(b"\n") or len(tail.split()) != 29):
        raise ValueError("invalid norm record")
    return n


def filename(directory, block):
    return directory/f"factors-{block:04d}.txt"


def small_primes(bound=50000000):
    """Product of small primes that can divide a feasible norm."""
    prime = bytearray(b"\x01")*(bound+1)
    prime[:2] = b"\x00\x00"
    for i in range(2, isqrt(bound)+1):
        if prime[i]:
            prime[i*i::i] = bytes((bound-i*i)//i+1)
    xs = [fmpz(i) for r in (1, 117) for i in range(r, bound+1, 118) if prime[i]]
    while len(xs) > 1:
        xs = [xs[i]*xs[i+1] for i in range(0, len(xs)-1, 2)]+xs[2*(len(xs)//2):]
    return xs[0]


def strip(norms, primes):
    """Batch gcd via a product tree. Later checks also cover unstripped primes."""
    tree = [list(map(fmpz, norms))]
    while len(tree[-1]) > 1:
        xs = tree[-1]
        tree.append([xs[i]*xs[i+1] for i in range(0, len(xs)-1, 2)]+xs[2*(len(xs)//2):])
    residues = [primes % tree[-1][0]]
    for xs in reversed(tree[:-1]):
        residues = [residues[i//2] % x for i, x in enumerate(xs)]
    for n, x in zip(norms, residues, strict=True):
        d = x.gcd(n)
        left = fmpz(n)
        while d != 1:
            left //= d
            d = d.gcd(left)
        yield n//int(left), int(left)


def accelerate(args):
    """A failed split costs time only. Every output still gets a full factorization."""
    program, pairs = args
    pending = [b for a, b in pairs if b > 1 and not fmpz(b).is_probable_prime()]
    # Deduplication is local to this batch, preserving the assignment order.
    pending = sorted(set(pending))
    splits = {}
    if pending:
        raw = "".join(str(n)+"\n" for n in pending)
        output = subprocess.run([program], text=True, input=raw, capture_output=True, check=True)
        for expected, line in zip(pending, output.stdout.splitlines(), strict=True):
            n, d, r = map(int, line.split())
            if n != expected or min(d, r) < 1 or d*r != n:
                raise ArithmeticError("unverified Lucas factor")
            splits[n] = d, r
    result = []
    for a, b in pairs:
        factors = []
        for part in (a, *splits.get(b, (b,))):
            if part <= 1:
                continue
            if certified(part):
                factors.append(part)
            else:
                factors.extend(int(q) for q, e in fmpz(part).factor() for _ in range(e))
        if prod(factors) != a*b or not all(map(certified, factors)):
            raise ArithmeticError("bad factorization")
        result.append(" ".join(map(str, sorted(factors)))+"\n")
    return result


def run(grid, directory, start, count, jobs, lucas=None):
    directory.mkdir(exist_ok=True)
    primes = small_primes() if lucas else None
    with grid.open("rb") as source, Pool(jobs) as pool:
        for raw in islice(source, start*BLOCK):
            if raw.startswith(b"#"):
                raise ValueError("requested range starts after the grid")
        for block in range(start, start+count):
            path = filename(directory, block)
            if path.exists():
                raise FileExistsError(path)
            rows = list(islice(source, BLOCK))
            if not rows or rows[0].startswith(b"#"):
                break
            end = next((i for i, line in enumerate(rows) if line.startswith(b"#")), len(rows))
            if end < BLOCK and end == len(rows):
                raise ValueError("incomplete last grid block")
            data = rows[:end]
            norms = list(map(norm, data))
            if lucas:
                pairs = list(strip(norms, primes))
                if len(pairs) != len(norms) or any(a*b != n for (a, b), n in zip(pairs, norms)):
                    raise ArithmeticError("bad prefilter product")
                batches = [(lucas, pairs[i:i+128]) for i in range(0, len(pairs), 128)]
                lines = (line for batch in pool.imap(accelerate, batches) for line in batch)
            else:
                lines = pool.imap(factor, norms, chunksize=32)
            digest = sha256()
            with NamedTemporaryFile(dir=directory, mode="wb", delete=False) as tmp:
                for _, line in zip(norms, lines, strict=True):
                    encoded = line.encode("ascii")
                    tmp.write(encoded)
                    digest.update(encoded)
            Path(tmp.name).rename(path)
            print(block, len(data), digest.hexdigest(), flush=True)
            if end < BLOCK:
                break


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("grid", type=Path)
    p.add_argument("directory", type=Path)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--blocks", type=int, default=1000)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--lucas", type=Path, help="optional compiled lucas59.cpp")
    args = p.parse_args()
    if args.start < 0 or min(args.blocks, args.jobs) < 1:
        p.error("invalid block range or worker count")
    run(args.grid, args.directory, args.start, args.blocks, args.jobs, args.lucas)


if __name__ == "__main__":
    main()
