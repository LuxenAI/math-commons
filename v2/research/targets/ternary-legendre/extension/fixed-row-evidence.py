"""Pack and replay physical mask searches, including their coverage of the six-lag boundary."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import gzip
import io
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
batch=runpy.run_path(str(HERE/"fixed-row-batch.py"))
arithmetic=runpy.run_path(str(HERE/"one-split-six.py"))
need=batch["need"]


def digest(x):
    return sha256(x).hexdigest()


def pins():
    return {s:digest((HERE/s).read_bytes()) for s in ("fixed-row-mates.cpp","fixed-row-batch.cpp",
                                                      "one-split-six-data.json")}


def build(dest,singles,slices):
    manifest=json.loads((dest/"manifest.json").read_text())
    need(manifest and len({v["p"] for v in manifest.values()})==1,"mixed or empty campaign")
    p=next(iter(manifest.values()))["p"]
    out={"format":1,"p":p,"pins":pins(),"slices":slices,"groups":[],"singles":[]}
    for key,g in sorted(manifest.items()):
        paths=sorted((dest/key).glob(f"*-of-{slices}.out"))
        need(g["source_sha256"]==out["pins"]["fixed-row-batch.cpp"] and
             digest(batch["data"](g["rows"]).encode())==g["packet_sha256"],"original campaign pins")
        original=[s for v in g["originals"].values() for s,u in v]
        out["groups"].append({"rows":g["rows"],"variance":g["variance"],"originals":sorted(original),
                              "packet":g["packet_sha256"],"cuts":[x.read_text() for x in paths]})
    if singles:
        out["singles"]=[x.read_text() for x in sorted(singles.glob("*.out"))]
    return out


def audit(d):
    need(d["format"]==1 and d["p"] in (53,59) and d["pins"]==pins(),"version or source pins")
    p=d["p"];slices=d["slices"]
    stock=arithmetic["load_records"](p)
    norm=arithmetic["proj"]["normalize"]
    first={norm(p,a,b) for a,b,k,v in stock}
    unresolved={norm(p,a,b) for a,b,k,v in stock if k in ("partial","open")}
    covered=set();hits={};summary=Counter()
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        for j,g in enumerate(d["groups"]):
            v=g["variance"];rows=g["rows"];original=g["originals"];paths=[]
            need(len(original)==len(set(original)) and set(original)<=first and not covered.intersection(original),
                 "batch input identity")
            mapped={s:batch["fold"](s) for s in original}
            need(sorted(set(a[1] for a in mapped.values()))==rows and all(a[0]==v for a in mapped.values()),
                 "original-to-normalized grouping")
            need(digest(batch["data"](rows).encode())==g["packet"],"Fourier prime packet")
            for i,raw in enumerate(g["cuts"]):
                path=root/f"{j}-{i}.out";path.write_text(raw);paths.append(path)
            result=batch["audit_files"]({"p":p,"rows":rows,"variance":v},paths,slices)
            summary["batch_first_masks"]+=sum(x["first_prime_masks"] for x in result["rows"])
            summary["batch_second_masks"]+=sum(x["second_prime_masks"] for x in result["rows"])
            earlier={r["row"]:r["mates"] for r in result["rows"]}
            for s,(_,z,u) in mapped.items():
                if earlier[z]:hits[s]={"dilation":u,"normalized_first":z,"mates":earlier[z]}
            covered.update(original);summary["batch_first_rows"]+=len(original)
        for i,raw in enumerate(d["singles"]):
            path=root/f"single-{i}.out";path.write_text(raw)
            head=raw.splitlines()[0].split()
            need(len(head)==3 and head[:2]==["first_row",str(p)] and head[2] in first,"singleton identity")
            s=head[2];need(s not in covered,"duplicate first row")
            with redirect_stdout(io.StringIO()):
                r=batch["old"]["check_search"](path,p,True,s)
            for name in ("first_prime_masks","second_prime_masks"):
                summary["single_"+name]+=r[name]
            if r["mates"]:hits[s]={"dilation":1,"normalized_first":s,"mates":r["mates"]}
            covered.add(s);summary["single_first_rows"]+=1
    rest=sorted(unresolved-covered)
    need(set(hits)<=unresolved,"exact pair contradicts an arithmetic exclusion")
    return {"p":p,"six_lag_rows":len(first),"arithmetic_residuals":len(unresolved),
            "physically_tested":len(covered),"covered_arithmetic_residuals":len(unresolved&covered),
            "remaining":rest,"mates":hits,"totals":dict(sorted(summary.items()))}


def main():
    ap=ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="mode",required=True)
    z=sub.add_parser("pack");z.add_argument("campaign",type=Path);z.add_argument("output",type=Path)
    z.add_argument("--singles",type=Path);z.add_argument("--slices",type=int,required=True)
    z=sub.add_parser("replay");z.add_argument("input",type=Path)
    for z in sub.choices.values():
        z.add_argument("--complete",action="store_true",help="require coverage of all arithmetic residuals")
        z.add_argument("--summary",type=Path)
    a=ap.parse_args()
    if a.mode=="pack":
        d=build(a.campaign,a.singles,a.slices)
    else:
        with gzip.open(a.input,"rt",encoding="ascii") as f:d=json.load(f)
    out=audit(d)
    if a.complete:need(not out["remaining"],"incomplete physical search")
    if a.summary:a.summary.write_text(json.dumps(out,indent=2)+"\n")
    if a.mode=="pack":
        raw=(json.dumps(d,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
        buffer=io.BytesIO()
        with gzip.GzipFile(fileobj=buffer,mode="wb",mtime=0,filename="") as z:z.write(raw)
        a.output.write_bytes(buffer.getvalue())
    print(out["p"],"first rows",out["six_lag_rows"],"arithmetic residuals",out["arithmetic_residuals"],
          "closed by physical search",out["covered_arithmetic_residuals"]-len(out["mates"]),
          "remaining",len(out["remaining"]),"exact first rows",len(out["mates"]),out["totals"])

if __name__=="__main__":
    main()
