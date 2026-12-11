"""Pack or verify the eight period-53 weight-13 cuts from the Cloud continuation."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = "240cda39c4b27103263b3d6d2eb98d6865ceee478413640e4b27433aed4d3dec"
NEW = [f"53-13-{cut}.txt" for cut in range(5, 13)]
SOURCE = "binary-unitary-filter.cpp"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def base_files(ext):
    blob = (ext / "search-checkpoint.json.gz").read_bytes()
    need(sha(blob) == BASE, "baseline checkpoint digest")
    frame = json.loads(gzip.decompress(blob))
    rows = {name.removeprefix("unit-filters/"): text
            for name, text in frame["files"].items() if name.startswith("unit-filters/")}
    pin = sha((ext / SOURCE).read_bytes())
    need(pin == frame["sources"][SOURCE] == rows["sha256"].strip(), "producer source pin")
    need({name for name in rows if name.startswith("53-13-")} ==
         {f"53-13-{c}.txt" for c in range(5)}, "original five cuts")
    return rows, pin


def replay(ext, rows, new):
    need(set(new) == set(NEW), "complete continuation requires cuts 5 through 12")
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        for name, text in {**rows, **new}.items():
            (dest / name).write_bytes(text.encode("ascii"))
        subprocess.run([sys.executable, "-IB", str(ext / "binary-unitary-audit.py"),
                        str(dest), "--require-complete"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension", type=Path, default=Path(__file__).resolve().parent,
                        help="checkout directory containing the baseline and audit")
    modes = parser.add_subparsers(dest="mode", required=True)
    pack = modes.add_parser("pack")
    pack.add_argument("unit_filters", type=Path)
    pack.add_argument("receipt", type=Path)
    modes.add_parser("verify").add_argument("receipt", type=Path)
    args = parser.parse_args()
    rows, pin = base_files(args.extension)
    header = {"schema": 1, "base_sha256": BASE, "producer_sha256": pin}
    if args.mode == "pack":
        for name, text in rows.items():
            need((args.unit_filters / name).read_bytes() == text.encode("ascii"),
                 "changed baseline file: " + name)
        new = {name: (args.unit_filters / name).read_bytes().decode("ascii") for name in NEW}
        replay(args.extension, rows, new)
        blob = (json.dumps({**header, "cuts": new}, sort_keys=True, indent=2) + "\n").encode()
        with args.receipt.open("xb") as out:
            out.write(blob)
    else:
        blob = args.receipt.read_bytes()
        obj = json.loads(blob)
        new = obj.pop("cuts")
        need(obj == header, "receipt header or source mismatch")
        replay(args.extension, rows, new)
    print("Receipt SHA-256", sha(blob))


if __name__ == "__main__":
    main()
