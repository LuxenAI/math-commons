"""Check a consecutive interval of ideals59 outputs and apply the third coordinate.

Run --generate to write missing vectors, then supply them with --vectors.
Only --partial accepts an interval shorter than the complete grid.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from multiprocessing import Pool
from pathlib import Path

from characters59 import CHI, OUT, cheap, coefficient, controls, lattice
from ideals59 import BLOCK, ROWS

ROW_COUNTS = {"residue", "odd inert", "forced bound", "no eligible split",
              "small denominator", "local bound", "character", "survives"}
PINNED = {
    (0, ROWS): (
        "67db0f31553bb43340593a91e4322972205ef4dad0d0e2677f97ccb6ade74b8b",
        {"character": 1686633, "forced bound": 1500702, "no eligible split": 950201,
         "odd inert": 2645300, "small denominator": 610258, "survives": 27115},
        {"tested": 4927500, "pass3": 1644074, "pass59": 27572}),
    (0, 56*BLOCK): (
        "ae01c5807ee11ca7ae91f6d5528b4e56dfa9fc8783fd23d8fc900c747a9358be",
        {"character": 416623, "forced bound": 371687, "no eligible split": 234688,
         "odd inert": 654808, "small denominator": 150520, "survives": 6682},
        {"tested": 1217378, "pass3": 405565, "pass59": 6779}),
}


def validate_footer(entry):
    if set(entry) != {"start", "stop", "rows", "patterns", "data", "factors"}:
        raise ValueError("missing or unknown coverage field")
    counts, patterns = entry["rows"], entry["patterns"]
    start, stop = entry["start"], entry["stop"]
    if (type(counts) is not dict or type(patterns) is not dict
            or not set(counts) <= ROW_COUNTS
            or set(patterns) != {"tested", "pass3", "pass59"}
            or any(type(x) is not int or x < 0 for x in
                   (start, stop, *counts.values(), *patterns.values()))
            or not 0 <= start < stop <= ROWS or start % BLOCK
            or (stop != ROWS and stop % BLOCK)
            or not patterns["tested"] >= patterns["pass3"] >= patterns["pass59"]
            or patterns["tested"] < counts.get("character", 0)+patterns["pass59"]):
        raise ValueError("invalid coverage counters")
    for key in ("data", "factors"):
        digest = entry[key]
        if (type(digest) is not str or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError("invalid coverage digest")


def read_part(path):
    data = []
    h = sha256()
    with path.open("rb") as src:
        for line in src:
            entry = json.loads(line)
            if isinstance(entry, dict):
                if src.read():
                    raise ValueError("unexpected data after footer")
                break
            h.update(line)
            data.append(entry)
        else:
            raise ValueError("missing coverage footer")
    validate_footer(entry)
    start, stop = entry["start"], entry["stop"]
    counts, patterns = entry["rows"], entry["patterns"]
    if (not 0 <= start < stop <= ROWS or h.hexdigest() != entry["data"]
            or sum(counts.values()) != stop-start or len(data) != counts.get("survives", 0)
            or sum(len(row[2]) for row in data) != patterns["pass59"]):
        raise ValueError("changed candidate stream")
    previous = start
    for index, profile, choices in data:
        if (not previous < index <= stop or len(profile) != 29 or sum(profile) or not choices
                or any(not pattern for pattern in choices)):
            raise ValueError("invalid candidate row")
        previous = index
    return data, entry


def collect(paths, partial=False):
    data = []
    totals, trials = Counter(), Counter()
    start = stop = None
    for path in paths:
        rows, meta = read_part(path)
        if stop is not None and meta["start"] != stop:
            raise ValueError("gap or duplicate interval")
        if start is None:
            start = meta["start"]
        stop = meta["stop"]
        totals.update(meta["rows"])
        trials.update(meta["patterns"])
        data.extend(rows)
    complete = start == 0 and stop == ROWS
    if not complete and not partial:
        raise ValueError("incomplete coverage, use --partial for exploration only")
    h = sha256()
    for row in data:
        h.update((json.dumps(row)+"\n").encode("ascii"))
    print("combined first-sieve SHA256", h.hexdigest(), flush=True)
    pin = PINNED.get((start, stop))
    if pin is not None:
        if (h.hexdigest(), dict(totals), dict(trials)) != pin:
            raise ArithmeticError("changed first-sieve input or coverage")
    elif complete:
        raise ArithmeticError("missing full first-sieve reference")
    required = {q for _, _, options in data for terms in options for q, _, _ in terms}
    print("full" if complete else "partial", start, stop, dict(totals), dict(trials),
          len(required), "distinct primes", flush=True)
    return data, required


def check(q, v):
    c = coefficient(q, v)
    if c[:2] != cheap(q):
        raise ArithmeticError(f"character disagreement for {q}")
    return c


def generate(q):
    v = lattice(q)
    if v is None:
        raise ArithmeticError(f"missing vector for {q}")
    check(q, v)
    return " ".join(map(str, [q]+v))+"\n"


def read_vectors(files, required):
    values = {}
    for path in files:
        with path.open() as src:
            for line in src:
                q, *v = map(int, line.split())
                if q not in required:
                    continue
                c = check(q, v)
                if c != values.setdefault(q, c):
                    raise ArithmeticError(f"inconsistent duplicate for {q}")
    print(len(values), "vectors checked", flush=True)
    return values


def screen(data, required, values, dest):
    if required != set(values):
        raise ArithmeticError(f"{len(required-set(values))} primes without a certificate")
    digest = sha256()
    for q, c in sorted(values.items()):
        digest.update((" ".join(map(str, [q, *c]))+"\n").encode("ascii"))
    print("coefficient SHA256", digest.hexdigest())
    passed = []
    tested = 0
    for index, profile, patterns in data:
        candidates = []
        for terms in patterns:
            tested += 1
            sums = [sum(t*CHI[j][k]*values[q][k] for q, j, t in terms) % m
                    for k, m in enumerate(OUT)]
            if any(sums[:2]):
                raise ArithmeticError("earlier coordinate failed")
            if not sums[2]:
                candidates.append(terms)
        if candidates:
            passed.append([index, profile, candidates])
    raw = "".join(json.dumps(row)+"\n" for row in passed).encode("ascii")
    print(tested, "tested,", len(passed), "rows,", sum(len(r[2]) for r in passed),
          "surviving patterns, SHA256", sha256(raw).hexdigest())
    with dest.open("xb") as out:
        out.write(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parts", type=Path, nargs="+")
    p.add_argument("--partial", action="store_true")
    p.add_argument("--vectors", type=Path, nargs="+", default=[])
    p.add_argument("--jobs", type=int, default=1)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--generate", type=Path)
    action.add_argument("--survivors", type=Path)
    args = p.parse_args()
    controls()
    data, required = collect(args.parts, args.partial)
    values = read_vectors(args.vectors, required)
    if args.generate:
        pending = sorted(required-set(values))
        with args.generate.open("x") as out, Pool(args.jobs) as pool:
            for i, row in enumerate(pool.imap(generate, pending, chunksize=8), 1):
                out.write(row)
                if i % 500 == 0 or i == len(pending):
                    out.flush()
                    print(i, "of", len(pending), "generated", flush=True)
    else:
        screen(data, required, values, args.survivors)


if __name__ == "__main__":
    main()
