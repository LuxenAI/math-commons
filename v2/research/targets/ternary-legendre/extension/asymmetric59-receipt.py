"""Collect full period-59 orbits and compare machine-independent replay digests."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sweep = runpy.run_path(str(HERE/"asymmetric59-sweep.py"))
L = sweep["L"]
need = sweep["need"]
digest = sweep["digest"]
FRONTIER = "c6646d30dd165f9db1603620941856f45f0d8e08d84ba8f8816a13ded9e6c0da"


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"))+"\n").encode("ascii")


def audit_orbit(index, entry, field, pins, directory, scratch, packets):
    mask = L["MASKS"][index]
    need(entry["index"] == index and entry["planes"] == list(mask), "incorrect mask")
    signs = entry["signs"]
    need(signs == sorted(set(signs)) and all(not n%2 for n in signs), "orientation convention")
    layout = L["Layout"](field, mask)
    keys = [(index, n, d) for n in signs for d in sweep["legal_deficits"](layout, n)]
    names = {"-".join(map(str, k))+".json" for k in keys}
    files = {f.name for f in directory.glob(str(index)+"-*.json")}
    need(files == names, "orbit {} expected {} tasks, found {}, missing {}, unexpected {}".format(
         index, len(names), len(files), len(names-files), len(files-names)))
    stream = sha256()
    totals = Counter()
    pairs = []
    for key in keys:
        label = "-".join(map(str, key))
        job = json.loads((directory/(label+".json")).read_text())
        need(job["pins"] == pins and job["key"] == list(key), "task identity "+label)
        raw = job["stdout"]
        values = sweep["result"](raw)
        need(values == job["result"] and values["kernel"] == 1 << len(layout.system.kernel),
             "task metrics "+label)
        if packets:
            packet = scratch/"replay.packet"
            L["save_packet"](layout.prepare(key[1], key[2]), packet, True)
            need(digest(packet) == job["packet"], "task packet "+label)
        solutions = []
        for line in raw.splitlines()[:-1]:
            xa, xb, ya, yb = map(int, line.split()[1:])
            need((xa^ya,xb^yb) == mask, "wrong difference in a reported pair")
            x = L["digits"]((xa, xb), 59)
            sign = sum(1<<i for i,j in enumerate(layout.support) if x[j] == (layout.m[j]+2)%3)
            need(sign == key[1] and x.count(key[2]) == 19, "reported pair outside task")
            solutions.append([xa,xb,ya,yb])
        solutions.sort()
        pairs.extend([[list(key), pair] for pair in solutions])
        stream.update(canonical([list(key), values, solutions]))
        for metric in ("phases","consistent","nonzero","balanced","exact"):
            totals[metric] += values[metric]
    return {"index":index, "planes":list(mask), "changes":len(layout.support), "orientations":len(signs),
            "tasks":len(keys), "counts":dict(totals), "pairs":pairs, "task_sha256":stream.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frontier", type=Path)
    parser.add_argument("tasks", type=Path)
    parser.add_argument("--orbits", nargs="+", type=int)
    parser.add_argument("--packets", action="store_true", help="also regenerate every input packet")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", type=Path)
    group.add_argument("--compare", type=Path)
    args = parser.parse_args()
    need(digest(args.frontier) == FRONTIER, "regenerate the full norm-sieved frontier")
    front = json.loads(args.frontier.read_text())
    expected = json.loads(args.compare.read_text()) if args.compare else None
    indices = args.orbits if args.orbits is not None else (
        [r["index"] for r in expected["orbits"]] if expected else list(range(8)))
    need(indices and indices == sorted(set(indices)) and all(0 <= i < len(L["MASKS"]) for i in indices),
         "invalid orbit selection")
    pins = {"source":digest(HERE/"asymmetric59-lift.cpp"), "layout":digest(HERE/"asymmetric59-lift.py"),
            "frontier":FRONTIER, "norm_receipt":digest(HERE/"asymmetric59-norm-receipt.json")}
    field = L["Field"](59)
    with TemporaryDirectory() as directory:
        rows = [audit_orbit(i,front[i],field,pins,args.tasks,Path(directory),args.packets) for i in indices]
    receipt = {"version":1,"pins":pins,"orbits":rows}
    if expected is not None:
        need(receipt == expected, "full-orbit replay differs from reference")
    else:
        args.write.write_text(json.dumps(receipt, indent=2)+"\n")
    for row in rows:
        print("complete orbit", row["index"], "tasks", row["tasks"], row["counts"], row["task_sha256"])


if __name__ == "__main__":
    main()
