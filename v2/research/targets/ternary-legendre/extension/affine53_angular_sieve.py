"""Filter previously verified grouped phase patterns through two extra bounds.

Requires both the grouped binary file and its first-sieve JSONL. Their digests,
row indices and profiles must agree. A failure before the checked footer leaves
an incomplete file that the final phase checker will reject.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import islice
import json
from math import prod
from multiprocessing import Pool
from pathlib import Path

from affine53_group import factors, read
from affine53_sieve import need
from angular53 import possible

RATIO = 86947452


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        while b := f.read(1<<20):
            h.update(b)
    return h.hexdigest()


def classify(task):
    row, n, parts, kummer = task
    _, d, options = row
    tail, rem = divmod(n, prod(parts))
    need(not rem, "group factors do not divide norm")
    fs = {}
    for part in [*parts, tail]:
        for q,e in factors(part).items():
            need(q not in fs and q%53 in (1,52), "wrong prime groups or residues")
            fs[q] = e
    need(prod(q**e for q,e in fs.items()) == n, "incorrect prime factorization")
    forced = prod(q**e for q,e in fs.items() if q%3==2)
    known, kept, counts = {}, [], Counter()
    accept = None
    for terms in options:
        r = prod(q**abs(t) for q,j,t in terms)
        if r not in known:
            extra = prod(q**abs(t) for q,j,t in terms if q%3==1)
            if forced*extra*RATIO > n:
                why = "quotient"
            elif not possible(fs,r):
                why = "quadratic"
            else:
                why = "survives"
            known[r] = why
        why = known[r]
        if kummer and why == "survives":
            if accept is None:
                from angular53_kummer import prepare
                accept = prepare(fs, tuple(d)+tuple(-x for x in d))
            if not accept(terms):
                why = "Kummer"
        counts[why] += 1
        if why == "survives":
            kept.append(terms)
    return [row[0],d,kept],counts


def run(args):
    previous = total = supplied = kept = 0
    base = digest(args.grouped)
    source, data, outdata = sha256(), sha256(), sha256()
    profiles, patterns = Counter(), Counter()
    foot = {}
    def paired(raw, src):
        nonlocal previous,total,supplied,foot
        it=read(raw)
        for line in src:
            source.update(line)
            row = json.loads(line)
            if isinstance(row,dict):
                foot = row
                need(not src.read(), "trailing first-sieve data")
                for k,d,n,parts in it: total=k
                break
            data.update(line)
            index, target, options = row
            need(index>previous and options and len(target)==13, "invalid first-sieve row")
            for k,d,n,parts in it:
                total=k
                if k==index:
                    need(list(d)==target, "profile alignment")
                    break
            else:
                raise ValueError("first-sieve index outside grouped file")
            previous=index
            supplied += len(options)
            yield row,n,parts,args.kummer
        else:
            raise ValueError("missing first-sieve footer")
    with args.grouped.open("rb") as raw,args.first.open("rb") as src,args.output.open("xb") as out,Pool(args.jobs) as pool:
        it=paired(raw,src)
        while batch:=list(islice(it,8192)):
            for row, stats in pool.imap(classify,batch,chunksize=32):
                patterns.update(stats)
                if not row[2]:
                    profiles["new exclusions"]+=1
                    continue
                profiles["survives"]+=1
                kept += len(row[2])
                line=(json.dumps(row)+"\n").encode("ascii")
                out.write(line)
                outdata.update(line)
            print(sum(profiles.values()),"profiles checked,",kept,"patterns retained",flush=True)
        need(previous<=total and supplied==foot["patterns"] and data.hexdigest()==foot["data"]
             and base==foot["norms"] and total==foot["rows"]==sum(foot["counts"].values())
             and sum(profiles.values())==foot["counts"].get("survives",0)
             and sum(patterns.values())==supplied and patterns["survives"]==kept,"coverage mismatch")
        profiles["earlier exclusions"]=total - sum(profiles.values())
        result=dict(norms=base,source=source.hexdigest(),data=outdata.hexdigest(),rows=total,
                    counts=dict(profiles),patterns=kept,pattern_counts=dict(patterns))
        line=json.dumps(result,sort_keys=True)
        out.write((line+"\n").encode("ascii"))
        print(line,flush=True)


if __name__=="__main__":
    a=ArgumentParser(description=__doc__)
    for field in ["grouped","first","output"]:
        a.add_argument(field,type=Path)
    a.add_argument("--jobs",type=int,default=1)
    a.add_argument("--kummer",action="store_true",help="also test both cubic angular characters")
    run(a.parse_args())
