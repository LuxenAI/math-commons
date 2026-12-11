"""Pack or audit the complete period-59 majority-color equality runs."""
import argparse
import gzip
import json
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
FILE = HERE / "run-equality59-receipt.json.gz"
API = run_path(str(HERE / "run-equality59.py"))
need = API["require"]
digest = API["digest"]
packed = API["packed"]
PIN = "f300cdf19cc387973c7d10134f044d8f5a6da7259719b8f9c563cc9985f96979"
# The mask counts, mask hashes, nonempty cuts, joint geometries, maximum free
# dimension, binary solutions and valid gap fillings of each of the two runs.
RUNS = {
    "68": (1083299, 4087409, 13189805838145713674, 11438470706119313382,
           346, 2673298, 27, 5, 0),
    "77": (4745416, 4745416, 16111741980176818581, 16111741980176818581,
           371, 3625516, 28, 10, 1),
}


def unpack(wrapper):
    need(set(wrapper) == {"value", "sha256"}, "invalid envelope")
    value = wrapper["value"]
    need(digest(packed(value)) == wrapper["sha256"], "invalid digest")
    return value


def read_run(folder):
    files = [folder / "coverage.json", *sorted(folder.glob("cut-*.json"))]
    need([x.name for x in files[1:]] == [f"cut-{i:04d}.json" for i in range(928)],
         "incomplete set of cut files")
    return [json.loads(f.read_bytes()) for f in files]


def local_test(x, y):
    """Evaluate the window count and all directed equations in actual digits."""
    for w in (x, y):
        for i in range(59):
            u, v, z = w[i-1], w[i], w[(i+1) % 59]
            slack = ((u == "0") != (v == "0")) + ((v == "0") != (z == "0"))
            slack += (u == z) + (u == v != "0") + (v == z != "0") - 1
            need(slack == 0, "nonzero window slack")
    counts = []
    for t in range(1, 59):
        d = [0, 0, 0]
        for w in (x, y):
            for i in range(59):
                d[(int(w[(i+t) % 59])-int(w[i])) % 3] += 1
        need(d[1] == d[2], "nonzero winding sum")
        counts.append(d)
    need(counts[:2] == [[36, 41, 41], [42, 38, 38]], "changed local filling")
    need(any(d != [38, 40, 40] for d in counts), "exact pair missed by the producer")


def verify(key, data, pinned):
    r, z = map(int, key)
    need(len(data) == 929, "missing coverage or cuts")
    meta = unpack(data[0])
    args = SimpleNamespace(p=59, size=20, r=r, z=z, mode="solve", solver="both")
    API["validate_meta"](meta, args)
    present = {}
    for i, wrapper in enumerate(data[1:]):
        v = unpack(wrapper)
        API["check_cut"](meta, v, i)
        if pinned:
            need(v["binary_sha256"] == PIN, "wrong producer executable")
        c = v["counts"]
        need(c["pairs"] == 0 and c["physical"] == len(v["words"]), "omitted word or exact pair")
        for tag, x, y in v["words"]:
            need((key, i, tag) == ("77", 9, "physical"), "unexpected physical witness")
            local_test(x, y)
        present[i] = v
    counts = [v["counts"] for v in present.values()]
    summary = tuple(meta[k] for k in ("first", "second", "first_hash", "second_hash"))
    summary += (sum(n > 0 for n in meta["sizes"]), sum(c["joint"] for c in counts),
                max(c["maxfree"] for c in counts), sum(c["binary"] for c in counts),
                sum(c["physical"] for c in counts))
    need(summary == RUNS[key], "summary mismatch")
    # A rebuilt binary can have a different hash. Compare all mathematical data,
    # coverage, input hashes, per-cut statistics and words in their original order.
    return [meta, *[(v["counts"], v["words"]) for v in present.values()]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", type=Path, default=FILE)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pack", type=Path, nargs=2, metavar=("DIR_68", "DIR_77"))
    mode.add_argument("--compare", type=Path, nargs=2, metavar=("DIR_68", "DIR_77"))
    args = parser.parse_args()
    if args.pack:
        data = {key: read_run(d) for key, d in zip(RUNS, args.pack)}
    else:
        data = json.loads(gzip.decompress(args.receipt.read_bytes()))
    need(set(data) == set(RUNS), "expected both complete runs")
    for index, key in enumerate(RUNS):
        reference = verify(key, data[key], True)
        if args.compare:
            other = verify(key, read_run(args.compare[index]), False)
            need(other == reference, "replay differs from reference")
        meta, *cuts = data[key]
        rows = {i: w["value"] for i, w in enumerate(cuts)}
        need(API["summarize"](meta["value"], rows), "partial run")
    if args.pack:
        with args.receipt.open("xb") as dest:
            with gzip.GzipFile(filename="", mode="wb", fileobj=dest, mtime=0) as f:
                f.write(packed(data) + b"\n")
    print("Receipt SHA-256", digest(args.receipt.read_bytes()))


if __name__ == "__main__":
    main()
