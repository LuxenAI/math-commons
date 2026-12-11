"""Run and replay complete weight-17 orbits, pausing on any exact witness."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import fcntl
import json
import os
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
W = runpy.run_path(str(HERE/"asymmetric59-weight17.py"))
L, S = W["L"], W["SWEEP"]
require, digest, canonical = W["require"], W["digest"], W["canonical"]
KEYS = ("phases","consistent","nonzero","balanced","exact")


def store(path, data):
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_bytes(canonical(data))
    if path.exists():
        require(path.read_bytes() == tmp.read_bytes(), "conflicting receipt")
        tmp.unlink()
    else:
        tmp.replace(path)


def read(raw, layout, neg, deficit):
    lines = raw.strip().splitlines()
    fields = lines[-1].split()
    require(fields[:2] == ["complete","59"] and len(fields)==16, "summary format")
    stats = dict(zip(fields[2::2],map(int,fields[3::2])))
    require(set(stats) == set(KEYS)|{"expected","kernel"}, "summary fields")
    kernel = 1 << len(layout.system.kernel)
    require(stats["kernel"] == kernel and stats["phases"] == stats["expected"] == (1<<29)+1,
            "incomplete phase coverage")
    pairs = set()
    for line in lines[:-1]:
        label,*values = line.split()
        pair = tuple(map(int,values))
        require(label == "pair" and len(pair) == 4 and all(0 <= w < 1<<59 for w in pair),
                "pair encoding")
        require(pair not in pairs and S["physical"](pair), "invalid physical witness")
        a,b,c,d = pair
        require((a^c,b^d) == layout.mask, "witness difference")
        x = L["digits"](pair[:2],59)
        signs = sum(1<<i for i,j in enumerate(layout.support) if x[j] == (layout.m[j]+2)%3)
        require(x.count(deficit) == 19 and signs == neg, "wrong orientation or deficit")
        pairs.add(pair)
    require(stats["consistent"] <= stats["phases"] and
            len(pairs) == stats["exact"] <= stats["balanced"] <= stats["nonzero"]
            <= kernel*stats["consistent"], "counter ordering")
    return stats,sorted(pairs)


def load(work):
    front = json.loads((work/"frontier.json").read_text())
    require(W["summary"](front) == json.loads((work/"screen.json").read_text()) and
            [r["index"] for r in front] == list(range(26)), "wrong weight-17 frontier")
    names = ["asymmetric59-"+s for s in ("lift.cpp","lift.py","sweep.py","weight17.py","run17.py")]
    pins = {s:digest(HERE/s) for s in names}
    pins["frontier"] = digest(work/"frontier.json")
    return front,pins


def tasks(entry,field):
    index = entry["index"]
    layout = W["layout_check"](field,tuple(entry["planes"]))
    require(len(layout.system.pivots) == entry["rank"], "binary rank")
    signs = entry["signs"]
    require(signs == sorted(set(signs)) and all(0 <= n < 1<<17 and n%2 == 0 for n in signs),
            "orientation list")
    keys = [[index,n,d] for n in signs for d in S["legal_deficits"](layout,n)]
    require(len(keys) == entry["tasks"] and len(signs) == entry["remaining"] and
            len({n for _,n,_ in keys}) == len(signs), "invalid deficit list")
    return layout,keys


def solve(binary,path,scratch,pins,layout,key,control):
    _,n,d = key
    data = layout.prepare(n,d)
    require(not data["zero"] and data["common"] == [14,14,14], "norm source or common sites")
    L["save_packet"](data,scratch,cyclic=True)
    coded = digest(scratch)
    if path.exists():
        job = json.loads(path.read_text())
        require(job["key"] == key and job["pins"] == pins and job["packet"] == coded and
                job["scalar_control"] == control, "stale job")
        raw = job["stdout"]
    else:
        require(binary is not None, "missing task")
        raw = subprocess.check_output([binary,scratch,"--cyclic"],text=True,close_fds=False)
        job = dict(key=key,pins=pins,packet=coded,stdout=raw,scalar_control=control)
    stats,pairs = read(raw,layout,n,d)
    if not path.exists():
        if control and not pairs:
            other = subprocess.check_output([binary,scratch],text=True,close_fds=False)
            require(read(other,layout,n,d) == (stats,pairs), "cyclic and scalar traversal disagree")
        store(path,job)
    return stats,pairs,coded


def orbit(work,entry,field,binary,pins,slot,workers):
    index = entry["index"]
    root = work/f"orbit-{index:02d}"
    if binary:
        root.mkdir(exist_ok=True)
    layout,keys = tasks(entry,field)
    totals,stream = Counter(),sha256()
    done = 0
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)/"job.txt"
        for i,key in enumerate(keys):
            if i % workers != slot:
                continue
            require(not (work/"witness.json").exists(), "paused for witness review")
            path = root/f"{i:05d}.json"
            stats,pairs,coded = solve(binary,path,scratch,pins,layout,key,i==0)
            if pairs:
                store(work/"witness.json",dict(key=key,pairs=pairs,stats=stats))
                raise ValueError("exact pair verified, pause to review")
            done += 1
            totals.update({k:stats[k] for k in KEYS})
            stream.update(canonical([key,coded,stats,pairs]))
            if binary and done%64==0:
                print("orbit",index,"shard",slot,workers,"done",done,dict(totals),flush=True)
    if binary is None:
        require(done == len(keys) and {p.name for p in root.glob("*.json")} ==
                {f"{i:05d}.json" for i in range(done)}, "missing or extra task")
    result = dict(index=index,tasks=done,counts=dict(totals),task_sha256=stream.hexdigest())
    print("finished",slot,workers,result,flush=True)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("--orbits",nargs="+",type=int,required=True)
    parser.add_argument("--shard",default="0/1")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run",type=Path)
    mode.add_argument("--verify",type=Path)
    a = parser.parse_args()
    slot,workers = map(int,a.shard.split("/"))
    require(0 <= slot < workers and (a.run or workers == 1),"invalid shard")
    require(a.orbits == sorted(set(a.orbits)) and all(0 <= i < 26 for i in a.orbits), "orbit set")
    front,pins = load(a.work)
    field = L["Field"](59)
    binary = a.run.resolve() if a.run else None
    with (a.work/f"shard-{slot}.lock").open("a") as handle:
        fcntl.flock(handle,fcntl.LOCK_EX | fcntl.LOCK_NB)
        if binary:
            with (a.work/"plan.lock").open("a") as guard:
                fcntl.flock(guard,fcntl.LOCK_EX)
                store(a.work/"plan.json",dict(shards=workers,binary=digest(binary),pins=pins))
        rows = [orbit(a.work,front[i],field,binary,pins,slot,workers) for i in a.orbits]
        if a.verify:
            store(a.verify,dict(pins=pins,orbits=rows))


if __name__ == "__main__":
    main()
