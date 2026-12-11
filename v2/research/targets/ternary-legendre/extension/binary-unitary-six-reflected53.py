"""Run and authenticate reflected masks for the six asymmetric minimum-weight supports."""
from argparse import ArgumentParser
from collections import defaultdict
import fcntl
import gzip
from hashlib import sha256
from itertools import zip_longest
import json
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import NamedTemporaryFile


HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE/"binary-unitary-reflected53.py"))
CHECK = BASE["CHECK"]
P, FULL = 53, (1 << 53)-1
INVENTORIES = {
    738835574146: "aa52a3a7fa97de1faf75342afbfc6d68b7c995b6636941c90f8fb28411c0f79b",
    8976818252114: "1d0b259c319783f88f23fff883d77f929d67ac2a5be6298e2857d8c01e938f38",
    81536280954894: "68f4530204e3eca25bf3448ffcc39a8192d343f5345e48e2b5507d91c418e135",
    97001837431075: "08e1dbe6c2c9137b679587c316bbc2e35476bc59ce1b042c2633be658b9fd62e",
    140808433329410: "c610013ea8ceb4a5c08779db2f172966922132fca04710744838b4a09cd5446f",
    175925667430658: "2bdeb472bf94b54b8f57d0b8018c88137c69408ebea269378236e1f28e07ac1b",
}
need, digest, install = BASE["need"], BASE["digest"], BASE["install"]


def catalog(binary):
    census = (HERE/"binary-unitary-53-13.json").read_bytes()
    need(digest(census) == "697c818f938409d63689ca31cd379f3c764dab5f61a67ea9b586e6cfa830dce5", "unit census pin")
    successful = {int(line.split()[3]) for cut in json.loads(census)["cuts"].values()
                  for line in cut.splitlines() if line.startswith("unit ") and line.split()[4] == "0"*13}
    need(successful == set(INVENTORIES) | {796115423306754}, "support representatives")
    rows = {}
    for s, pin in INVENTORIES.items():
        data = subprocess.check_output([binary,"list",str(s)])
        need(digest(data) == pin, "independent inventory differs")
        rows[s] = [tuple(map(int,line.split())) for line in data.splitlines()]
    return rows


def convolution(mask, support):
    sites = [j for j in range(P) if support >> j & 1]
    return sum(1 << j for j in range(P) if sum(mask >> ((j-i)%P) & 1 for i in sites) % 2)


def digits(a, f):
    return "".join("0" if a >> j & 1 else "1" if f >> j & 1 else "2" for j in range(P))


def read_record(s, meta, raw):
    lines = raw.splitlines()
    fields = lines[-1].split()
    need(fields[0] == "complete" and tuple(map(int,fields[1:5])) == meta, "wrong case or incomplete")
    counts = list(map(int, fields[5:]))
    need(len(counts) == 55 and counts[0] == (1 << meta[3]) and counts == sorted(counts, reverse=True)
         and counts[-1] == len(lines)-1, "invalid counters")
    a, b = meta[:2]
    words = []
    for line in lines[:-1]:
        tag, aa, ff, bb, gg = line.split()
        f, g = int(ff), int(gg)
        need(tag == "pair" and (int(aa),int(bb)) == (a,b) and not (f & a or g & b)
             and f.bit_count() == g.bit_count() == 18 and f & ~FULL == 0 and g & ~FULL == 0
             and convolution(a,s) == b and convolution(f,s) == g, "invalid witness masks")
        need(CHECK["literal_pair_counts"]((a,f,FULL^a^f),(b,g,FULL^b^g)) == [[34,36,36]]*52,
             "witness fails directed counts")
        pair = (digits(a,f),digits(b,g))
        need(pair not in words, "duplicate witness")
        words.append(pair)
    return counts, words


def direct_controls(s, meta):
    a,b,t,d = meta
    need(convolution(a,s) == b, "literal first color")
    free = [j for j in range(P) if not a >> j & 1]
    def subsets(part):
        fis = [1 << j for j in part]
        gis = [convolution(1 << j,s) for j in part]
        f = g = 0
        for i in range(1 << len(part)):
            if i:
                k = (i & -i).bit_length()-1
                f ^= fis[k]
                g ^= gis[k]
            yield f,g
    left = defaultdict(list)
    for f,g in subsets(free[:18]):
        left[g & b].append((f,g))
    counts = [0]*55
    for f2,g2 in subsets(free[18:]):
        for f1,g1 in left.get(g2 & b, ()):
            f, g = f1 | f2, g1 ^ g2
            counts[0] += 1
            if f.bit_count() != 18:
                continue
            counts[1] += 1
            if g.bit_count() != 18:
                continue
            counts[2] += 1
            x, y = (a,f,FULL^a^f), (b,g,FULL^b^g)
            for j in range(1,P):
                m,n = CHECK["directed"](x,j,P)
                mm,nn = CHECK["directed"](y,j,P)
                if m+mm != 34 or n+nn != 36:
                    break
                counts[2+j] += 1
    return counts


def check_last_pair_of_assignments():
    s, a = 738835574146, 916529043103921
    b = convolution(a,s)
    finalists = ((3518751838408268, 774691879172547, [32,34,40]),
                 (4571918373228802, 3385853718643764, [32,40,34]))
    for f,g,tenth in finalists:
        need(f.bit_count() == g.bit_count() == 18 and not (a & f or b & g)
             and convolution(f,s) == g, "invalid lag-nine completer")
        counts = CHECK["literal_pair_counts"]((a,f,FULL^a^f),(b,g,FULL^b^g))
        need(counts[:10] == [[34,36,36]]*9+[tenth], "literal tenth lag")
    print("Two lag-nine assignments fail direct tenth-lag counts",flush=True)



def pins():
    names = ("binary-unitary-six-reflected53.cpp","binary-unitary-reflected53.cpp","binary-unitary-53-13.json")
    return {name: digest((HERE/name).read_bytes()) for name in names}


def keyset(rows):
    # Deal one case from each support in turn. Indices remain fixed on restart.
    return [(s,meta) for turn in zip_longest(*rows.values()) for s,meta in zip(rows,turn) if meta is not None]


def safe_raw(receipt, key, cases):
    s,a,raw = receipt
    need((s,a) in cases and key == (s,a), "unknown or misplaced case")
    return read_record(s,cases[s,a],raw)


def run(binary, work, rows, limit, output):
    work.mkdir(parents=True, exist_ok=True)
    tasks = keyset(rows)
    cases = {(s,m[0]):m for s,m in tasks}
    with (work/"writer.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        header = {"schema":1, "sources":pins(), "binary_sha256":digest(binary.read_bytes())}
        install(work/"manifest.json", (json.dumps(header,sort_keys=True)+"\n").encode("ascii"))
        done = {}
        def accept(entry):
            s,a,raw,checksum = entry
            encoded = json.dumps([s,a,raw],separators=(",",":")).encode("ascii")
            need(digest(encoded) == checksum and (s,a) not in done, "corrupt or duplicate checkpoint")
            counts, words = safe_raw([s,a,raw],(s,a),cases)
            done[s,a] = raw
            if words:
                witness = {"support":s,"A":a,"B":cases[s,a][1],"words":words}
                install(work/"witness.json", (json.dumps(witness,indent=2)+"\n").encode())
                print("exact pair",json.dumps(witness),flush=True)
            return words
        for journal in sorted(work.glob("segment-*.jsonl")):
            with journal.open("rb") as existing:
                for line in existing:
                    # A killed append may leave a final partial line. A resumed run
                    # always starts a new segment and recomputes that single case.
                    if line.endswith(b"\n") and accept(json.loads(line)):
                        return
        if len(done) < len(tasks) and limit != 0:
            with NamedTemporaryFile(dir=work,prefix="segment-",suffix=".jsonl",delete=False) as journal:
                proc = subprocess.Popen([binary,"stream"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
                try:
                    new = 0
                    for s,meta in tasks:
                        a = meta[0]
                        if (s,a) in done:
                            continue
                        proc.stdin.write(f"{s} {a}\n")
                        proc.stdin.flush()
                        lines = []
                        while True:
                            line = proc.stdout.readline()
                            need(line.endswith("\n"), "solver stopped before completion")
                            lines.append(line)
                            if line.startswith("complete "):
                                break
                        raw = "".join(lines)
                        encoded = json.dumps([s,a,raw],separators=(",",":")).encode("ascii")
                        entry = [s,a,raw,digest(encoded)]
                        words = accept(entry)
                        journal.write((json.dumps(entry,separators=(",",":"))+"\n").encode("ascii"))
                        journal.flush()
                        os.fsync(journal.fileno())
                        new += 1
                        if words:
                            return
                        if len(done) % 1000 == 0:
                            print(len(done),"of",len(tasks),"checked",flush=True)
                        if new == limit:
                            break
                finally:
                    proc.stdin.close()
                    proc.stdout.close()
                    need(proc.wait() == 0, "solver stream failed")
        print(len(done),"of",len(tasks),"receipts checked",flush=True)
        if output is not None:
            need(len(done) == len(tasks), "incomplete receipt")
            obj = {"schema":1, "pins":pins(), "records":[[s,m[0],done[s,m[0]]] for s,m in tasks]}
            install(output,gzip.compress((json.dumps(obj,separators=(",",":"))+"\n").encode("ascii"),mtime=0))


def verify(path, rows):
    obj = json.loads(gzip.decompress(path.read_bytes()))
    records = obj.pop("records")
    tasks = keyset(rows)
    need(obj == {"schema":1,"pins":pins()} and len(records) == len(tasks), "incomplete or wrong archive")
    totals = {s:[0]*55 for s in rows}
    for (s,meta),(rs,a,raw) in zip(tasks,records):
        need((s,meta[0]) == (rs,a), "archive order or scope")
        c,words = read_record(s,meta,raw)
        totals[s] = [x+y for x,y in zip(totals[s],c)]
        for pair in words:
            print("exact pair",s,a,*pair)
    for s,tally in totals.items():
        print(s,len(rows[s]),"cases; counts",*tally)
    print("receipt SHA-256",digest(path.read_bytes()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    modes = parser.add_subparsers(dest="mode",required=True)
    modes.add_parser("controls")
    r = modes.add_parser("run")
    r.add_argument("work",type=Path)
    r.add_argument("--limit",type=int)
    r.add_argument("--output",type=Path)
    modes.add_parser("verify").add_argument("receipt",type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve()
    rows = catalog(binary)
    if args.mode == "verify":
        verify(args.receipt,rows)
    elif args.mode == "run":
        if args.limit is not None and args.limit < 0:
            parser.error("require a nonnegative limit")
        run(binary,args.work,rows,args.limit,args.output)
    else:
        check_last_pair_of_assignments()
        for s,group in rows.items():
            meta = max(group,key=lambda m:m[3])
            output = subprocess.check_output([binary,"stream"],input=f"{s} {meta[0]}\n",text=True)
            c,_ = read_record(s,meta,output)
            need(c == direct_controls(s,meta), "direct subset-join mismatch")
            print("independent completion agrees",s,*meta,c[:5],flush=True)


if __name__ == "__main__":
    main()
