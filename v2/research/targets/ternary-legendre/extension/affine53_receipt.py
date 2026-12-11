"""Verify the pinned outputs of the length-53 odd-norm searches.

Each mode names a different coverage claim. Supply files in the order printed
by --help. Selection reads the full norm stream and checks both endpoint hashes.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json


GRID = ("8dbf2af3beeefcc0e5c3e4bdfb76e4b1db659537f98d5b39cdc1807d768205f4",
        "6d59404ecf38d5d8f2916516370fd3e0f1a3cd991a1d96986030b115520303ce")
CAP8 = ("f0c25cf444e25ee1537321555570150a64952f1e1ac7d1f058632485c37860d9",
        "92e1673d9287324ae507eb38c5b2daee07031b4d4f18cf6a76475ed157cc7385",
        "65f4e05fc84c02b7afa394913d9dbcaf62d029f14414761e756124a7e9f687ea",
        "8c2a05f1d84268b7d143a08d85272aff69adaf388d622da6d24865ef98bbf20b")
EDGE_INPUT = "d7ab62c87c0c50e0dc327ded58f3c6848fd8be59377f5249181a87bde4c22c19"


EDGE = (EDGE_INPUT,
        "b9e6aa4898b9b7fa126ef2d03bec863b33e9902bda3ba54068ec67f426841f0a",
        "9e5c70ba3555a243f1fdcd13c4feff92642beb27679870ca389b81af4dcec4d1",
        "fd9666dd08af529eb047aa15288ba08e87e4e1efe25c270df45a4b7ba472bead")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verified(path, expected, size=None):
    h = sha256()
    with path.open("rb") as src:
        while block := src.read(1 << 20):
            h.update(block)
    require(h.hexdigest() == expected, f"wrong SHA-256 for {path}")
    if size is not None:
        require(path.stat().st_size == size, f"wrong size for {path}")


def check_final(path, expected):
    stats = Counter()
    with path.open() as src:
        for line in src:
            row = json.loads(line)
            require(isinstance(row, list) and len(row) == 4 and len(row[1]) == 13
                    and row[2] and row[3] in {"no 17", "no 18", "no partition"},
                    "unexpected final row")
            stats[row[3]] += 1
    require(stats == expected, f"incorrect final outcomes {stats}")


def select(source, target):
    hh, out = sha256(), sha256()
    n = saved = 0
    with source.open("rb") as src, target.open("xb") as dst:
        while chunk := src.read(29 * 32768):
            require(len(chunk) % 29 == 0, "partial norm record")
            hh.update(chunk)
            n += len(chunk) // 29
            small = b"".join(chunk[i:i+29] for i in range(0, len(chunk), 29)
                             if chunk[i] == 1 or chunk[i] >= 5)
            dst.write(small)
            out.update(small)
            saved += len(small) // 29
    require(n == 32971002 and hh.hexdigest() == GRID[1], "source is not the full pinned norm stream")
    require(saved == 210141 and out.hexdigest() == EDGE_INPUT, "incorrect edge selection")


def main():
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for name, labels in {"grid": ("profiles", "norms"),
                         "cap8": ("profiles", "norms", "data", "final"),
                         "edge": ("norms", "grouped", "data", "final"),
                         "select-edge": ("norms", "output")}.items():
        sub = modes.add_parser(name)
        for label in labels:
            sub.add_argument(label, type=Path)
    a = parser.parse_args()
    if a.mode == "grid":
        verified(a.profiles, GRID[0], 13 * 42446601)
        verified(a.norms, GRID[1], 29 * 32971002)
    elif a.mode == "cap8":
        for path, digest, size in zip((a.profiles, a.norms, a.data, a.final), CAP8,
                                      (13 * 37425, 29 * 30481, None, None)):
            verified(path, digest, size)
        check_final(a.final, {"no 17": 3, "no partition": 3})
    elif a.mode == "edge":
        for path, digest in zip((a.norms, a.grouped, a.data, a.final), EDGE):
            verified(path, digest)
        check_final(a.final, {"no 17": 14, "no partition": 7})
    elif a.mode == "select-edge":
        select(a.norms, a.output)
    print(a.mode, "verified")


if __name__ == "__main__":
    main()
