"""Verify, run and pack the reflected quartic-quotient search at period 53."""
from argparse import ArgumentParser
from collections import defaultdict
import fcntl
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import NamedTemporaryFile


HERE = Path(__file__).resolve().parent
SOURCE = HERE/"binary-unitary-reflected53.cpp"
CHECK = runpy.run_path(str(HERE/"binary-unitary-quartic-completion53.py"))
INVENTORY = "2463585e3c558b73426be6ffff60d4963049a624dba9ffb2c3e9d45ff89f65fb"
P = 53
FULL = (1 << P) - 1


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(data):
    return sha256(data).hexdigest()


def capture(binary, *args):
    return subprocess.check_output([str(binary), *map(str, args)])


def inventory(binary):
    data = capture(binary, "list")
    need(digest(data) == INVENTORY, "inventory differs from the independent census")
    rows = [tuple(map(int, line.split())) for line in data.splitlines()]
    need(len(rows) == 880 and len({a for a,b,t,d in rows}) == 880, "duplicate or missing mask")
    return rows


def direct_half(sites):
    x = y = 0
    images = [CHECK["literal_product"](1 << j) for j in sites]
    for i in range(1 << len(sites)):
        if i:
            k = (i & -i).bit_length() - 1
            x ^= 1 << sites[k]
            y ^= images[k]
        yield x, y


def direct_control(meta):
    # Independent of column elimination: enumerate both 18-site powersets,
    # matching their images literally on B before counting all physical words.
    a, b, _, _ = meta
    free = [j for j in range(P) if not a >> j & 1]
    left = defaultdict(list)
    for f,g in direct_half(free[:18]):
        left[g & b].append((f,g))
    counts = [0]*55
    for f_right,g_right in direct_half(free[18:]):
        for f_left,g_left in left.get(g_right & b, ()):
            f = f_right | f_left
            g = g_right ^ g_left
            counts[0] += 1
            if f.bit_count() != 18:
                continue
            counts[1] += 1
            if g.bit_count() != 18:
                continue
            counts[2] += 1
            x, y = (a, f, FULL^a^f), (b, g, FULL^b^g)
            for j in range(1, P):
                equal, plus = CHECK["directed"](x, j, P)
                eq2, plus2 = CHECK["directed"](y, j, P)
                if (equal+eq2, plus+plus2) != (34, 36):
                    break
                counts[2+j] += 1
    return counts


def check_finalists():
    a = 141507674980417
    b = CHECK["literal_product"](a)
    finalists = ((1432683603305868, 4776555796570125, [38, 40, 28]),
                 (7433007976454706, 2821498509891776, [38, 28, 40]))
    for f, g, eighth in finalists:
        need(CHECK["literal_product"](f) == g and not (f & a or g & b)
             and f.bit_count() == g.bit_count() == 18, "finalist masks")
        differences = CHECK["literal_pair_counts"]((a,f,FULL^a^f), (b,g,FULL^b^g))
        need(differences[:8] == [[34,36,36]]*7+[eighth], "literal finalist differences")
    print("Both lag-seven survivors fail the literal eighth-lag count")



def parse(meta, data):
    lines = data.decode("ascii").splitlines()
    fields = lines[-1].split()
    need(fields[0] == "complete" and tuple(map(int, fields[1:5])) == meta, "incomplete or wrong mask")
    counts = list(map(int, fields[5:]))
    need(len(counts) == 55 and counts[0] == 1 << meta[3] and counts == sorted(counts, reverse=True)
         and counts[-1] == len(lines)-1, "inconsistent counters")
    a, b, _, _ = meta
    seen = set()
    for line in lines[:-1]:
        tag, aa, ff, bb, gg = line.split()
        xa, f, yb, g = map(int, (aa,ff,bb,gg))
        need(tag == "pair" and (xa,yb) == (a,b) and f not in seen and f&~FULL == 0
             and (f&a) == (g&b) == 0 and f.bit_count() == g.bit_count() == 18
             and CHECK["literal_product"](f) == g, "invalid physical witness")
        seen.add(f)
        need(CHECK["literal_pair_counts"]((a,f,FULL^a^f), (b,g,FULL^b^g)) == [[34,36,36]]*52,
             "invalid witness differences")
    return counts


def install(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            try:
                os.link(name, path)
            except FileExistsError:
                need(path.read_bytes() == data, "conflicting file: "+str(path))
        finally:
            name.unlink()


def solve(binary, work, rows, limit, output):
    work.mkdir(parents=True, exist_ok=True)
    pins = {"source_sha256": digest(SOURCE.read_bytes()), "binary_sha256": digest(binary.read_bytes()),
            "inventory_sha256": INVENTORY}
    payload = []
    spent = 0
    with (work/"run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for meta in rows:
            path = work/f"{meta[0]}.json"
            if not path.exists():
                if limit is not None and spent >= limit:
                    continue
                result = capture(binary, "solve", meta[0])
                parse(meta, result)
                encoded = {**pins, "stdout": result.decode("ascii"), "sha256": digest(result)}
                install(path, (json.dumps(encoded, sort_keys=True)+"\n").encode("ascii"))
                spent += 1
            entry = json.loads(path.read_bytes())
            raw = entry.pop("stdout").encode("ascii")
            need(entry == {**pins, "sha256": digest(raw)}, "damaged or mixed-source checkpoint")
            parse(meta, raw)
            payload.append(raw.decode("ascii"))
            if len(payload) % 100 == 0:
                print(len(payload), "checked", flush=True)
        if output is not None:
            need(len(payload) == len(rows), "incomplete receipt")
            # Executable hashes are local restart pins. The portable result pins its source.
            obj = {"schema": 1, "source_sha256": pins["source_sha256"], "inventory_sha256": INVENTORY,
                   "records": payload}
            install(output, gzip.compress((json.dumps(obj, separators=(",",":"))+"\n").encode("ascii"), mtime=0))
    print(len(payload), "verified mask receipts;", spent, "new")


def verify(path, rows):
    obj = json.loads(gzip.decompress(path.read_bytes()))
    records = obj.pop("records")
    need(obj == {"schema":1, "source_sha256":digest(SOURCE.read_bytes()), "inventory_sha256":INVENTORY}
         and len(records) == len(rows), "receipt header or coverage")
    totals = [0]*55
    for meta, record in zip(rows, records):
        counts = parse(meta, record.encode("ascii"))
        totals = [a+b for a,b in zip(totals, counts)]
    print(len(rows), "templates,", totals[:3], "physical, first-balanced, both-balanced")
    print("successive lag survivors", totals[3:])
    print("receipt SHA-256", digest(path.read_bytes()))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("controls")
    run = modes.add_parser("run")
    run.add_argument("work", type=Path)
    run.add_argument("--limit", type=int)
    run.add_argument("--output", type=Path)
    modes.add_parser("verify").add_argument("receipt", type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve()
    rows = inventory(binary)
    if args.mode == "controls":
        CHECK["check_controls"]()
        check_finalists()
        for meta in (rows[0], next(m for m in rows if m[0] == 35539769262337)):
            counts = parse(meta, capture(binary, "solve", meta[0]))
            need(counts == direct_control(meta), "direct subset control mismatch")
            print(meta[0], "direct subset join agrees", counts[:8])
    elif args.mode == "verify":
        verify(args.receipt, rows)
    else:
        if args.limit is not None and args.limit < 0:
            parser.error("require a nonnegative limit")
        solve(binary, args.work, rows, args.limit, args.output)
