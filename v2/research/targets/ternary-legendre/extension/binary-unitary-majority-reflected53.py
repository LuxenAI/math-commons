"""Run or verify the reflected 18-site color search with a weight-13 quotient."""
import argparse
from collections import Counter
import fcntl
import gzip
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
AFFINE = runpy.run_path(str(HERE/"binary-unitary-affine-color53.py"))
need, install = AFFINE["need"], AFFINE["INSTALL"]
CHUNK = 256
INVENTORIES = {
    738835574146: "ebf1d77b6afa2f02bfa8cc2ef24855ed9236844bb5172119e4806fe3604a421a",
    8976818252114: "58e4067732f3262f0ac808da903c78ba56b7ab89e8d89c7504adf8e83b18712f",
    81536280954894: "7eb11fcb9e40d455fb4f85220c4bbabdf78a9386cdccb2e5b5ee6b93752be9f8",
    97001837431075: "83b0f4856546a9eef09b8481eb20bc324795f8b81fc8685ae3596cace2aea6ce",
    140808433329410: "c119813f128408c125727d9087c72e4a6f2e6cf6998b215e4f321fde52fe9e4c",
    175925667430658: "e055aee032bb311da2388c877a7fc80092fd47ab0cfeaf0be7ded5f0c30c3fa6",
    796115423306754: "66c4f55c09c8ab35e68bc6eb7433711ab402a3e8daf6bbb567caef2c2c256238",
}


def packed(value):
    return json.dumps(value, separators=(",",":"), sort_keys=True).encode("ascii")


def metadata():
    names = ("binary-unitary-majority-reflected53.cpp","binary-unitary-reflected53.cpp",
             "binary-unitary-53-13.json","binary-unitary-majority-reflected53.py")
    return dict(schema=1, inventories={str(s):h for s,h in INVENTORIES.items()},
                sources={n:sha256((HERE/n).read_bytes()).hexdigest() for n in names})


def inventory(binary):
    need(AFFINE["support_reps"]() == sorted(INVENTORIES), "changed support classes")
    groups = []
    for s,pin in INVENTORIES.items():
        data = subprocess.check_output([binary,"list",str(s)])
        need(sha256(data).hexdigest() == pin, "inventory differs")
        groups.append([(s,*map(int,line.split())) for line in data.splitlines()])
    return [r for turn in zip_longest(*groups) for r in turn if r is not None]


def validate(counts):
    need(1 <= len(counts) < 55 and all(type(n) is int and n > 0 for n in counts)
         and counts == sorted(counts,reverse=True), "malformed zero-hit record")
    n = counts[0]
    need(n & (n-1) == 0 and (1<<18) <= n <= (1<<35), "physical kernel cardinality")


def parse(case, lines):
    s,a,b = case
    tag, aa, bb, *raw = lines[-1].split()
    need(tag == "counts" and (int(aa),int(bb)) == (a,b), "case identity")
    counts = list(map(int,raw))
    need(len(counts)==55, "missing lag counters")
    pairs = []
    for line in lines[:-1]:
        tag, f, g = line.split()
        need(tag=="pair","unexpected solver output")
        pairs.append([int(f),int(g)])
    if pairs or counts[-1]:
        need(AFFINE["product"](s,a)==b, "wrong primary output")
        AFFINE["validate"]((s,0,a,b),dict(counts=counts,pairs=pairs),len(AFFINE["lifts"]((s,0,a,b))))
        return counts,pairs
    while counts and counts[-1]==0:
        counts.pop()
    validate(counts)
    return counts,[]


def summarize(rows, results):
    sums = Counter()
    dims = Counter()
    for case,counts in zip(rows, results, strict=True):
        validate(counts)
        dims[counts[0].bit_length()-1] += 1
        sums.update(dict(enumerate(counts)))
    print("cases",len(results),"kernel dimensions",dict(sorted(dims.items())))
    print("physical, input-balanced, both-balanced",*[sums[j] for j in range(3)])
    print("successive lags",*[sums[j] for j in range(3,55)])


def unpack(path, start, count):
    obj = json.loads(gzip.decompress(path.read_bytes()))
    rows = obj["rows"]
    need(obj["start"]==start and len(rows)==count and sha256(packed(rows)).hexdigest()==obj["sha256"],
         "damaged or displaced chunk")
    for c in rows:
        validate(c)
    return rows


def run(binary, rows, work, output, max_new):
    work.mkdir(parents=True,exist_ok=True)
    with (work/"writer.lock").open("a") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX | fcntl.LOCK_NB)
        header = metadata()
        runtime = dict(portable=header, executable=sha256(binary.read_bytes()).hexdigest())
        install(work/"pins.json",packed(runtime))
        witness = work/"witness.json"
        if witness.exists():
            w = json.loads(witness.read_bytes())
            case = tuple(w["case"])
            need(case in rows and parse(case,w["raw"])[1], "invalid previous witness")
            print("Verified exact witness",witness,flush=True)
            return
        results = []
        new = 0
        with subprocess.Popen([binary,"stream"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            try:
                for start in range(0,len(rows),CHUNK):
                    chunk = rows[start:start+CHUNK]
                    path = work/f"cases-{start:06d}.json.gz"
                    if not path.exists():
                        if max_new is not None and new >= max_new:
                            print("Paused after",len(results),"checked cases",flush=True)
                            return
                        values = []
                        for case in chunk:
                            s,a,b = case
                            proc.stdin.write(f"{s} {a}\n")
                            proc.stdin.flush()
                            lines = []
                            while True:
                                line = proc.stdout.readline()
                                need(line, "incomplete solver output")
                                lines.append(line.strip())
                                if lines[-1].startswith("counts "):
                                    break
                                need(lines[-1].startswith("pair "), "unexpected native record")
                            counts, pairs = parse(case,lines)
                            if pairs:
                                install(witness,packed(dict(case=case,raw=lines)))
                                print("Verified exact witness",witness,flush=True)
                                return
                            values.append(counts)
                        body = dict(start=start, rows=values, sha256=sha256(packed(values)).hexdigest())
                        install(path,gzip.compress(packed(body),compresslevel=3,mtime=0))
                        new += 1
                    results.extend(unpack(path,start,len(chunk)))
                    if len(results) % (64*CHUNK)==0:
                        print(len(results),"of",len(rows),"verified",flush=True)
            finally:
                proc.stdin.close()
                need(proc.wait()==0,"native solver failed")
        summarize(rows,results)
        install(output,gzip.compress(packed(dict(header=header,results=results)),compresslevel=6,mtime=0))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    modes = p.add_subparsers(dest="mode",required=True)
    modes.add_parser("inventory")
    solve=modes.add_parser("run")
    solve.add_argument("work",type=Path)
    solve.add_argument("output",type=Path)
    solve.add_argument("--max-new-chunks",type=int)
    modes.add_parser("verify").add_argument("receipt",type=Path)
    args=p.parse_args()
    binary=args.binary.resolve()
    rows=inventory(binary)
    if args.mode=="inventory":
        print("cases",len(rows))
    elif args.mode=="run":
        need(args.max_new_chunks is None or args.max_new_chunks>=0,"negative chunk limit")
        run(binary,rows,args.work,args.output,args.max_new_chunks)
    else:
        obj=json.loads(gzip.decompress(args.receipt.read_bytes()))
        need(obj["header"]==metadata(),"receipt pins changed")
        summarize(rows,obj["results"])
        print("receipt SHA-256",sha256(args.receipt.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
