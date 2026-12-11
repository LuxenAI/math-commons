"""Independent checks using Blackthorn's CC0 tables and candidate data.

Pass the directory containing the five unmodified files from Zenodo 24992746.
Only Python 3.8+ and the standard library are needed.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
import hashlib
import io
from itertools import product
import json
from math import comb, gcd
from pathlib import Path
from zipfile import ZipFile

DIGESTS = {
    "-counts.tsv": "3e48ba0b78daaa59fcc0d9e372fc12ac4b24b59b5bb4f45452e7a69ea042625e",
    "-data.tar.zst": "cdd1f8c81a643117243e415827d1bca58a1e92d1f1f5b46eb4aefd8c2ccebfe0",
    "-orbits.tsv": "6c3ef2033abee1ee5cb32b664a230239d9b01ef7fb2508a093d7a01c0dff06ee",
    "-supplement.zip": "11250c81c73a770c3a5b512ac77dc923dbe0dd24af1501572dcf7f583315a938",
    ".pdf": "8291b9381e2f41e38f9c0baf0f89dbe5ddb380bfc6f99c12bca2743dce14ac4f",
}


def require(ok, description):
    if not ok:
        raise ValueError(description)


def read_table(data):
    return list(csv.DictReader(io.StringIO(data.decode("ascii")), delimiter="\t"))


def check_pair(a, b, n):
    require(len(a) == len(b) == n and set(a+b) <= {0, 1, 2}, "unexpected word")
    h = (n+1)//3
    for s in range(1, n):
        bins = Counter((x-y) % 3 for w in (a, b) for x, y in zip(w, w[s:]+w[:s]))
        require((bins[0], bins[1], bins[2]) == (2*h-2, 2*h, 2*h),
                f"invalid pair at {n}, shift {s}")


@lru_cache(maxsize=2048)
def single(word):
    # For each shift and conjugate reversal, rotate the alphabet so the
    # initial letter is zero. Restoring phases then multiplies the size by 3.
    options = set()
    adjoint = tuple(-x for x in word[::-1])
    for row in (word, adjoint):
        for j, first in enumerate(row):
            options.add(bytes((x-first) % 3 for x in row[j:]+row[:j]))
    return min(options), 3*len(options)


def orbit(a, b):
    n = len(a)
    blocks = set()
    for unit, sign in product(range(1, n), (1, -1)):
        if gcd(unit, n) != 1:
            continue
        left, right = [single(tuple(sign*w[j*unit % n] % 3 for j in range(n)))
                       for w in (a, b)]
        blocks.add((left, right))
        blocks.add((right, left))
    key = min((x, y) for (x, _), (y, _) in blocks)
    return key, sum(s*t for (_, s), (_, t) in blocks)


def positive_cases(files):
    totals = defaultdict(Counter)
    seen = set()
    for row in read_table(files["-orbits.tsv"].read_bytes()):
        n = int(row["length"])
        a, b = json.loads(row["rows"])
        check_pair(a, b, n)
        key, size = orbit(a, b)
        require(key == (bytes(a), bytes(b)) and key not in seen, "canonical form")
        require(size == int(row["orbit_size"]), "orbit size")
        seen.add(key)
        totals[n]["orbits"] += 1
        totals[n]["ordered_tuples"] += size
    require(set(totals) == set(range(2, 45, 3)), "positive length coverage")
    counts = read_table(files["-counts.tsv"].read_bytes())
    require([int(row["length"]) for row in counts] == list(range(2, 57, 3)), "table lengths")
    for row in counts:
        n = int(row["length"])
        if n == 53:
            require(row["class"] == "open", "expected open entry at 53")
            continue
        for field in ("orbits", "ordered_tuples"):
            require(totals[n][field] == int(row[field]), f"table mismatch at {n}")
    mass = sum(t["ordered_tuples"] for t in totals.values())
    require((len(seen), mass) == (155, 140296824), "aggregate counts")
    print(f"Verified {len(seen)} disjoint positive orbits with {mass} ordered pairs.")


def matches(word):
    # The omitted shifts are negatives of these, so have the same values.
    return [sum(x == y for x, y in zip(word, word[s:]+word[:s])) - 15
            for s in range(1, 24)]


def signature(values, modulus):
    bins = [0] * (modulus**2)
    for s, x in enumerate(values, 1):
        doubled = min(2*s, 47-2*s)
        y = values[doubled-1]
        bins[(x % modulus)*modulus + y % modulus] += 1
    return tuple(bins)


def terminal_cases(archive):
    cells = read_table(gzip.decompress(archive.read("census/47/join-records/cells.tsv.gz")))
    buckets = read_table(gzip.decompress(archive.read("census/47/join-records/buckets.tsv.gz")))
    pairs = read_table(archive.read("census/47/candidates/literals.tsv"))
    require((len(cells), len(buckets), len(pairs)) == (77390, 1024, 794), "record counts")
    supports = (comb(47, 15)//47 + comb(23, 7))//46
    require(supports == 347653944, "Burnside total")
    require(sum(int(row["frames"]) for row in cells) == 236962311, "eligible supports")
    mass = sum(int(row["rows"]) for row in cells)
    require(mass == sum(int(b["bank_rows"]) for b in buckets) == 111437696977, "bank size")
    incidence = Counter(int(p["bucket"]) for p in pairs)
    require(set(incidence) <= set(range(1024)), "invalid bucket")
    for i, b in enumerate(buckets):
        require(i == int(b["bucket"]), "bucket order")
        for run in ("primary", "independent"):
            require(b[run+"_rows"] == b["bank_rows"] and int(b[run+"_hits"]) == 0,
                    f"join total for bucket {i}")
            require(int(b[run+"_candidates"]) == incidence[i], f"candidate count in bucket {i}")

    words = set()
    histograms = {}
    for pair in pairs:
        for side in ("left", "right"):
            cell = int(pair[side+"_cell"])
            index = int(pair[side+"_bucket_row"])
            require(0 <= cell < len(cells) and 0 <= index < int(cells[cell]["rows"]),
                    "out-of-range candidate address")
            word = pair[side+"_word"]
            require(Counter(word) == {"0": 15, "1": 16, "2": 16}, "content")
            words.add(word)
            histograms[word] = matches(word)
        a, b = (histograms[pair[side+"_word"]] for side in ("left", "right"))
        require(sorted(a) != sorted(-x for x in b), "listed pair survives match histogram")
    require(len(words) == 1588, "repeated terminal word")
    matrix = []
    for modulus in (2, 3, 4, 5):
        hist = Counter(signature(row, modulus) for row in histograms.values())
        collisions = sum(hist[signature([-x for x in row], modulus)]
                         for row in histograms.values())
        matrix.append((modulus, len(hist), collisions))
    require(matrix == [(2, 47, 142228), (3, 1181, 1262), (4, 1585, 14), (5, 1588, 0)],
            f"unexpected signature counts {matrix}")
    print(f"{supports} support classes by Burnside, {mass} rows in recorded buckets.")
    print("All 794 listed pairings fail the histogram of match counts across shifts.")
    print(f"Modulus, distinct two-lag signatures, compatible ordered pairs: {matrix}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    files = {}
    for suffix, digest in DIGESTS.items():
        path = args.directory / ("cyclic-ternary-census"+suffix)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"hash mismatch {path}")
        files[suffix] = path
    positive_cases(files)
    with ZipFile(files["-supplement.zip"]) as archive:
        terminal_cases(archive)


if __name__ == "__main__":
    main()
