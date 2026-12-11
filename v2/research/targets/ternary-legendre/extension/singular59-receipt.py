"""Check the two independent enumerations and agreement joins at period 59."""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import runpy
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE/"singular59-census.py"))
require, digest = C["require"], C["digest"]


def audit(text,expansion,matched):
    fields = text.split()
    require(fields[::2] == ["affine","labelled","profiles","complementary"], "audit fields")
    values = dict(zip(fields[::2],map(int,fields[1::2])))
    require(values["affine"] == expansion["affine"] == matched["rows"] and
            values["labelled"] == expansion["labelled"] and 0 < values["profiles"] <= values["affine"]
            and values["complementary"] == matched["matched_through"][-1] == len(matched["candidates"]),
            "agreement joins disagree")
    return values


def second(text,totals):
    lines = text.splitlines()
    require(len(lines) == 16, "incomplete interleaved run")
    cuts = []
    for k,line in enumerate(lines[:-1]):
        kind,index,tested,physical,balanced = line.split()
        require(kind == "interleaved" and int(index) == k, "interleaved order")
        a,b,c = map(int,(tested,physical,balanced))
        require(a >= b >= c >= 0, "interleaved accounting")
        cuts.append(dict(left=k,tested=a,physical=b,balanced=c))
    require(lines[-1].split()[0] == "same" and
            list(map(int,lines[-1].split()[1:])) == [totals[k] for k in ("tested","physical","balanced")],
            "independent enumeration totals")
    require(all(sum(r[k] for r in cuts) == v for k,v in totals.items()), "interleaved totals")
    return cuts


def full(work):
    census = json.loads((work/"census.json").read_text())
    require(census["cpp_sha256"] == [digest(HERE/f"singular59-{key}.cpp") for key in ("cover","census")],
            "primary sources changed")
    tables = C["tables"]()
    require(len(census["cuts"]) == 15, "cut count")
    for i,r in enumerate(census["cuts"]):
        require(r["left"] == i and r["tested"] == sum(x*y for x,y in tables[i]) and
                digest(work/f"cut-{i:02d}.txt") == r["sha256"], "cut mismatch")
    totals = census["totals"]
    require(all(sum(r[k] for r in census["cuts"]) == v for k,v in totals.items()), "primary totals")
    expansion = census["expansion"]
    require(C["check_expansion"](work/"masks.txt",totals["balanced"]) == expansion, "mask file")
    match = json.loads((work/"match.json").read_text())
    require(match["masks_sha256"] == expansion["sha256"] and len(match["matched_through"]) == 30,
            "wrong match input")
    audit_data = audit((work/"audit.txt").read_text(),expansion,match)
    replay = second((work/"second.txt").read_text(),totals)
    return dict(census=census, interleaved=replay, match=match, audit=audit_data)


def archive(work,dest):
    tmp = dest.with_suffix(".tmp")
    with (work/"masks.txt").open("rb") as data, tmp.open("wb") as f:
        with gzip.GzipFile(filename="",fileobj=f,mode="wb",mtime=0,compresslevel=6) as out:
            shutil.copyfileobj(data,out)
    tmp.replace(dest)


def unpack(work,compressed,receipt):
    work.mkdir(parents=True,exist_ok=True)
    tmp = work/"masks.tmp"
    with gzip.open(compressed,"rb") as source, tmp.open("wb") as out:
        shutil.copyfileobj(source,out)
    census = receipt["census"]
    require(C["check_expansion"](tmp,census["totals"]["balanced"]) == census["expansion"],
            "archived mask mismatch")
    tmp.replace(work/"masks.txt")
    C["store"](work/"census.json",census)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("receipt",type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write-masks",type=Path,help="write the receipt and a compressed table")
    group.add_argument("--from-masks",type=Path,help="recheck both joins from a compressed table")
    parser.add_argument("--audit",type=Path,help="compiled independent agreement counter")
    args = parser.parse_args()
    if args.write_masks:
        data = full(args.work)
        archive(args.work,args.write_masks)
        C["store"](args.receipt,data)
    else:
        data = json.loads(args.receipt.read_text())
        if args.from_masks:
            require(args.audit is not None, "provide the independent counter")
            unpack(args.work,args.from_masks,data)
            matcher = runpy.run_path(str(HERE/"singular59-match.py"))
            matcher["main"](args.work)
            require(json.loads((args.work/"match.json").read_text()) == data["match"], "norm join")
            with (args.work/"masks.txt").open("rb") as stream:
                text = subprocess.check_output([args.audit.resolve()],stdin=stream,text=True,close_fds=False)
            require(audit(text,data["census"]["expansion"],data["match"]) == data["audit"], "direct join")
        else:
            require(full(args.work) == data, "full replay differs")
    print(data["census"]["totals"])
    print(data["audit"])


if __name__ == "__main__":
    main()
