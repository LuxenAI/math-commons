"""Pack or resume the four ongoing finite searches without host-specific artifacts."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import gzip
import io
import json
import re
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / "search-checkpoint.json.gz"
SOURCES = ("asymmetric59-lift.cpp", "asymmetric59-lift.py", "asymmetric59-norm-receipt.json",
           "asymmetric59-sweep.py", "fixed-row-batch.py", "fixed-row-batch.cpp", "fixed-row-mates.py",
           "ternary-lift.py", "binary-unitary-filter.cpp", "affine-one-quarter.cpp",
           "four-run-masks.cpp", "four-run-pilot.cpp", "run-equality.cpp", "one-split-pair-mixed59.py")
GROUPS = ("59-1-0", "59-2-0")
PILOTS = ("four-masks.txt", "grid59", "pilot59a", "pilot59b")
SWEEP = runpy.run_path(str(HERE/"asymmetric59-sweep.py"))
FIXED = runpy.run_path(str(HERE/"fixed-row-batch.py"))
digest = SWEEP["digest"]
need = SWEEP["need"]


def pinned():
    return {name: digest(HERE/name) for name in SOURCES}


def pack(root, pilot, dest):
    # Include only finished records. Ignore transient .pending files, logs and executables.
    files = {"asym59-frontier.json", "single-batch59/manifest.json",
             "unit-filters/sha256", "quarter-one/source"}
    for pattern in ("asym59-exact/*.json", "single-batch59/*/*-of-3.out",
                    "unit-filters/*.txt", "quarter-one/*.txt"):
        files.update(x.relative_to(root).as_posix() for x in root.glob(pattern))
    raw = {name: (root/name).read_text(encoding="ascii") for name in sorted(files)}
    for key in PILOTS:
        src = (root/"four-run"/key) if pilot is None else Path(str(pilot)+"-"+key)
        raw["four-run/"+key] = src.read_text(encoding="ascii")
    frame = {"version": 1, "sources": pinned(), "files": raw}
    validate(frame)
    payload = (json.dumps(frame, sort_keys=True, separators=(",", ":"))+"\n").encode("ascii")
    data = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=data, mode="wb", mtime=0) as out:
        out.write(payload)
    with dest.open("xb") as output:
        output.write(data.getvalue())
    print("SHA-256", digest(dest))


def validate(frame):
    need(frame["version"] == 1 and frame["sources"] == pinned(), "check out the pinned sources")
    raw = frame["files"]
    front = raw["asym59-frontier.json"]
    norm = runpy.run_path(str(HERE/"asymmetric59-receipt.py"))["FRONTIER"]
    need(sha256(front.encode()).hexdigest() == norm, "orientation frontier")
    pins = {"source": digest(HERE/"asymmetric59-lift.cpp"), "layout": digest(HERE/"asymmetric59-lift.py"),
            "frontier": norm, "norm_receipt": digest(HERE/"asymmetric59-norm-receipt.json")}
    need(raw["unit-filters/sha256"].strip() == digest(HERE/"binary-unitary-filter.cpp"), "filter pin")
    need(raw["quarter-one/source"].strip() == digest(HERE/"affine-one-quarter.cpp"), "quarter pin")
    catalog = json.loads(raw["single-batch59/manifest.json"])
    need(sorted(catalog) == list(GROUPS), "fixed-row groups")
    for group in catalog.values():
        need(group["source_sha256"] == digest(HERE/"fixed-row-batch.cpp"), "fixed-row source")
        packet = FIXED["data"](group["rows"]).encode("ascii")
        need(sha256(packet).hexdigest() == group["packet_sha256"], "reconstructed packet")
    counts = Counter()
    for name, body in raw.items():
        need(body.isascii() and "\0" not in body, "non-text record")
        if name in ("asym59-frontier.json", "single-batch59/manifest.json",
                    "quarter-one/source", "unit-filters/sha256"):
            continue
        if name in {"four-run/"+s for s in PILOTS}:
            need(all(re.fullmatch(r"(?:(?:row|result) )?[-0-9 ]+", t) for t in body.splitlines()),
                 "pilot data")
            counts["pilots"] += 1
            continue
        m = re.fullmatch(r"asym59-exact/([0-7])-([0-9]+)-([0-2])\.json", name)
        if m:
            key = list(map(int, m.groups()))
            row = json.loads(body)
            need(row["key"] == key and row["pins"] == pins and
                 SWEEP["result"](row["stdout"]) == row["result"], "phase task "+name)
            need(all(re.fullmatch("[0-9a-f]{64}", row[x]) for x in ("packet", "executable")), "pins")
            counts["phase"+str(key[0])] += 1
            continue
        m = re.fullmatch(r"single-batch59/(59-[12]-0)/([0-9]+)-([0-2])-of-3\.out", name)
        if m:
            group, cut, sl = m.groups()
            lines = body.splitlines()
            need(int(cut) < 20 and lines[0].split()[4:] == catalog[group]["rows"]
                 and lines[-1].split()[:4] == ["cut",cut,sl,"3"], "batch cut "+name)
            counts[group] += 1
            continue
        m = re.fullmatch(r"unit-filters/([0-9]+)-([0-9]+)-([0-9]+)\.txt", name)
        if m:
            p,k,c = m.groups()
            need(body.splitlines()[-1].split()[:4] == ["cut",p,k,c] and int(c)<int(k), "unit cut")
            counts["units-"+p+"-"+k] += 1
            continue
        m = re.fullmatch(r"quarter-one/53-([2468])-([0-9]+)\.txt", name)
        need(m is not None, "unexpected receipt path "+name)
        r,j = m.groups()
        need(int(j)<32 and body.splitlines()[-1].split()[:5] == ["cut","53",r,j,"32"], "quarter cut")
        counts["quarter-"+r] += 1
    need(counts["pilots"] == 4 and all(counts["quarter-"+r] == 32 for r in "2468"), "static scans")
    print("checked", json.dumps(counts, sort_keys=True), flush=True)


def restore(root, archive):
    with gzip.open(archive, "rb") as f:
        data = f.read(32*1024*1024+1)
    need(len(data) <= 32*1024*1024, "unexpected size")
    if archive.resolve() == ARCHIVE.resolve():
        need(digest(ARCHIVE) == "240cda39c4b27103263b3d6d2eb98d6865ceee478413640e4b27433aed4d3dec",
             "wrong published archive")
    frame = json.loads(data.decode("ascii"))
    validate(frame)
    files = frame["files"]
    for group, row in json.loads(files["single-batch59/manifest.json"]).items():
        files["single-batch59/"+group+".packet"] = FIXED["data"](row["rows"])
    root.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        path = root/name
        need(root in path.resolve().parents and not path.is_symlink(), "destination path")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            need(path.read_bytes() == body.encode("ascii"), "conflicting data at "+name)
        else:
            with path.open("xb") as f:
                f.write(body.encode("ascii"))
    print("restored", len(files), "records and inputs")


def remaining(root, mode):
    if mode == "fixed":
        fixed = root/"single-batch59"
        for cut in range(20):
            for sl in range(3):
                for group in GROUPS:
                    path = fixed/group/f"{cut}-{sl}-of-3.out"
                    if not path.exists():
                        yield path, (cut, sl, group)
    else:
        for c in range(13):
            path = root/"unit-filters"/f"53-13-{c}.txt"
            if not path.exists():
                yield path, (c,)


def resume(root, mode, binary, index, total):
    need(0 <= index < total, "shard range")
    if mode == "units":
        need((root/"unit-filters/sha256").read_text().strip() == digest(HERE/"binary-unitary-filter.cpp"),
             "wrong unit source")
    else:
        fixed = root/"single-batch59"
        groups = json.loads((fixed/"manifest.json").read_text())
        for g in GROUPS:
            need(digest(fixed/(g+".packet")) == groups[g]["packet_sha256"] and
                 digest(HERE/"fixed-row-batch.cpp") == groups[g]["source_sha256"], "batch source or input")
    jobs = []
    for path, args in remaining(root, mode):
        # Assign by absolute ordinal. Interrupted or out-of-order jobs never move between shards.
        ordinal = args[0] if mode == "units" else (3*args[0]+args[1])*2+GROUPS.index(args[2])
        if ordinal % total == index:
            jobs.append((path,args))
    print(mode, index, "of", total, "pending", len(jobs), flush=True)
    if binary is None:
        return
    for path,args in jobs:
        if path.exists():
            continue
        if mode == "fixed":
            cut,sl,group = args
            FIXED["run"](binary, fixed/(group+".packet"), cut, cut, sl, 3, path)
        else:
            c, = args
            text = subprocess.check_output([str(binary.resolve()),"53","13",str(c)], text=True)
            need(text.splitlines()[-1].startswith(f"cut 53 13 {c} "), "wrong unit job")
            with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", suffix=".pending") as tmp:
                tmp.write(text)
            Path(tmp.name).replace(path)
        print("complete",path.name,flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    p = subs.add_parser("pack")
    p.add_argument("root", type=Path)
    p.add_argument("--pilot-prefix", type=Path, help="optional import of the original pilot output names")
    p.add_argument("output", type=Path)
    p = subs.add_parser("restore")
    p.add_argument("root", type=Path)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    for name in ("units", "fixed"):
        p = subs.add_parser(name)
        p.add_argument("root", type=Path)
        p.add_argument("--binary", type=Path)
        p.add_argument("--shard", default="0/1")
    a = parser.parse_args()
    if a.mode == "pack":
        pack(a.root, a.pilot_prefix, a.output)
    elif a.mode == "restore":
        restore(a.root.resolve(), a.archive)
    else:
        i,n = map(int, a.shard.split("/"))
        resume(a.root.resolve(), a.mode, a.binary, i, n)
