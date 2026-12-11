"""Enumerate affine correspondences of a single color for the seven weight-13 units at 53."""
from argparse import ArgumentParser
from collections import Counter
import fcntl
import gzip
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
CHECK = runpy.run_path(str(HERE / "binary-unitary-quartic-completion53.py"))
INSTALL = runpy.run_path(str(HERE / "binary-unitary-reflected53.py"))["install"]
P = 53
FULL = (1 << P) - 1
INVENTORY = "07f632ee3dfa6672bceb092c5abbe42bdfb3d00a57b9a21a919b4286850dcda6"
need = CHECK["require"]
rotate, dilation, kernel = (CHECK[name] for name in ("rotate", "dilation", "kernel"))


def support_reps():
    census = runpy.run_path(str(HERE / "binary-unitary-labels.py"))
    cuts = census["raw_cuts"](HERE / "binary-unitary-53-13.json", HERE)
    target = [cuts[f"53-13-{i}.txt"] for i in range(13)]
    result = sorted(int(line.split()[3]) for data in target
                    for line in data.splitlines() if line.startswith("unit "))
    need(len(set(result)) == len(result) == 7, "unit support census")
    return result


def product(u, a):
    out = 0
    while a:
        bit = a & -a
        out ^= rotate(u, bit.bit_length() - 1)
        a ^= bit
    return out


def inventory():
    rows = []
    for u in support_reps():
        need(product(u, dilation(u, P-1)) == 1, "unit check")
        for s in range(2, P-1):
            _, basis = kernel((j, rotate(u, j) ^ (1 << (s * j % P))) for j in range(P))
            need(len(basis) <= 14, "unexpected kernel dimension")
            a = 0
            for i in range(1, 1 << len(basis)):
                a ^= basis[(i & -i).bit_length() - 1]
                if a.bit_count() in (17, 18):
                    b = dilation(a, s)
                    need(product(u, a) == b, "affine color does not match convolution")
                    rows.append((u, s, a, b))
    rows.sort()
    encoded = "".join("%d %d %d %d\n" % row for row in rows).encode("ascii")
    need(sha256(encoded).hexdigest() == INVENTORY, "disagreement with field inventory")
    return rows


def lifts(row):
    u, _, a, b = row
    free = [j for j in range(P) if not (a >> j & 1)]
    rank, basis = kernel((j, rotate(u, j) & b) for j in free)
    lifted = [(f, product(u, f)) for f in basis]
    need(len(lifted) + rank == len(free) and all(f & a == g & b == 0 for f, g in lifted),
         "invalid physical basis")
    return lifted


def validate(row, result, dim):
    u, _, a, b = row
    counts = result["counts"]
    pairs = result["pairs"]
    need(len(counts) == 55 and all(type(n) is int and n >= 0 for n in counts) and
         counts == sorted(counts, reverse=True) and counts[0] == 1 << dim and
         counts[-1] == len(pairs) == len({f for f, g in pairs}), "coverage or witness count")
    for f, g in pairs:
        need(0 <= f <= FULL and 0 <= g <= FULL and (a & f) == (b & g) == 0 and
             f.bit_count() == g.bit_count() == 35 - a.bit_count() and product(u, f) == g,
             "witness color classes")
        hist = CHECK["literal_pair_counts"]((a, f, FULL ^ a ^ f), (b, g, FULL ^ b ^ g))
        need(hist == [[34, 36, 36]] * 52, "witness fails literal digit test")


def run_one(binary, row, basis):
    _, _, a, b = row
    lines = [f"{a} {b} {len(basis)}", *(f"{f} {g}" for f, g in basis)]
    raw = subprocess.check_output([binary], input="\n".join(lines) + "\n", text=True).splitlines()
    pairs = []
    for line in raw[:-1]:
        tag, f, g = line.split()
        need(tag == "pair", "unknown solver record")
        pairs.append([int(f), int(g)])
    fields = raw[-1].split()
    need(fields[0] == "counts", "missing solver counts")
    record = {"counts": list(map(int, fields[1:])), "pairs": pairs}
    validate(row, record, len(basis))
    return record


def identity():
    return {"schema": 1, "inventory": INVENTORY,
            "cpp_sha256": sha256(Path(__file__).with_suffix(".cpp").read_bytes()).hexdigest()}


def pack(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def summary(records):
    totals = Counter()
    for record in records:
        totals.update(dict(enumerate(record["counts"])))
    print(len(records), "mask cases")
    print("physical, first balanced, both balanced:", [totals[j] for j in range(3)])
    print("successive directed lags:", [totals[j] for j in range(3,55)])


def production(rows, binary, work, out):
    work.mkdir(exist_ok=True, parents=True)
    pins = {**identity(), "exe_sha256": sha256(binary.read_bytes()).hexdigest()}
    records = []
    with (work / "worker.lock").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for n, row in enumerate(rows):
            path = work / ("%d-%d-%d.json" % row[:3])
            basis = lifts(row)
            if not path.exists():
                record = run_one(binary, row, basis)
                INSTALL(path, pack({**pins, "case": list(row), "result": record}))
            entry = json.loads(path.read_bytes())
            record = entry.pop("result")
            need(entry == {**pins, "case": list(row)}, "checkpoint identity")
            validate(row, record, len(basis))
            if record["pairs"]:
                raise RuntimeError(f"exact witness verified and saved in {path}")
            records.append(record)
            if (n + 1) % 200 == 0:
                print(n + 1, "cases verified", flush=True)
        INSTALL(out, gzip.compress(pack({**identity(), "results": records}), mtime=0))
    summary(records)


def verify(rows, path):
    receipt = json.loads(gzip.decompress(path.read_bytes()))
    records = receipt.pop("results")
    need(receipt == identity() and len(records) == len(rows), "receipt identity or coverage")
    for row, record in zip(rows, records):
        validate(row, record, len(lifts(row)))
    summary(records)


def control(binary):
    CHECK["check_controls"]()
    u = sum(1 << h for h in CHECK["H"])
    a = 35539769262337
    b = product(u, a)
    row = u, 0, a, b
    result = run_one(binary, row, lifts(row))
    need(result["counts"][:7] == [1048576, 137912, 73060, 8218, 66, 4, 0]
         and not result["pairs"], "quartic reference")
    # With the identity operator every unrestricted second color is physical.
    # A small coordinate subset permits a literal check for either primary weight.
    for size in (17, 18):
        a = (1 << size) - 1
        extra = 35 - size
        fixed = ((1 << (extra-1)) - 1) << size
        free = 1 << (size + extra - 1)
        basis = [(fixed,fixed), (free, free)]
        result = run_one(binary, (1,1,a,a), basis)
        need(result["counts"][:3] == [4,1,1], "17- and 18-site completion control")
    print("quartic directed-lag reference and both color orderings passed")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("inventory")
    modes.add_parser("control").add_argument("binary", type=Path)
    run = modes.add_parser("run")
    run.add_argument("binary", type=Path)
    run.add_argument("work", type=Path)
    run.add_argument("output", type=Path)
    modes.add_parser("verify").add_argument("receipt", type=Path)
    args = parser.parse_args()
    if args.mode == "control":
        control(args.binary.resolve())
    else:
        cases = inventory()
        if args.mode == "inventory":
            print(len(cases), "mask cases;", INVENTORY)
        elif args.mode == "verify":
            verify(cases, args.receipt)
        else:
            production(cases, args.binary.resolve(), args.work, args.output)
