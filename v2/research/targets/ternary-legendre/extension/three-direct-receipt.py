"""Check complete direct template coverage and optionally replay the period-specific receipt."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
D=runpy.run_path(str(HERE/"three-direct.py"))
need=D["need"]


def source_pins():
    src=(HERE/"three-mixed.cpp").read_bytes()
    # Reconstruct the archived sorted-only code using the release's three explicit mode switches.
    lines=[];stack=[]
    for line in src.splitlines(keepends=True):
        if line.startswith(b"#ifdef THREE_MIXED_HASH"):
            stack.append(False)
        elif stack and line.startswith(b"#else"):
            stack[-1]=True
        elif stack and line.startswith(b"#endif"):
            stack.pop()
        elif all(stack):
            lines.append(line)
    need(not stack,"unbalanced conditional index")
    return {"release":sha256(src).hexdigest(),"sorted_predecessor":sha256(b"".join(lines)).hexdigest()}


def gather(p,locations):
    sources=source_pins()
    out={};binary={}
    for d in locations:
        for path in sorted(d.glob(f"{p}-*.json")):
            row=json.loads(path.read_text());key=tuple(row["key"])
            need(d.is_dir() and row["p"]==p and key not in out,"overlap or wrong period")
            prod=row["pins"];sx=prod["source_sha256"]
            tag=next((k for k,v in sources.items() if v==sx),None)
            need(tag and D["summary"](row["stdout"],p,key)==row["counts"],"unknown source or wrong log")
            digest=prod["executable_sha256"]
            need(binary.get(tag,digest)==digest,"source with unreported producer binary")
            binary[tag]=digest
            out[key]={"key":list(key),"seam":row["seam"],"source":tag,"counts":row["counts"],
                      "stdout_sha256":sha256(row["stdout"].encode()).hexdigest()}
    return {"period":p,"sources":sources,"producer_binaries":binary,"runs":[out[k] for k in sorted(out)]}


def verify(obj):
    p=obj["period"];need(p in (53,59) and obj["sources"]==source_pins(),"invalid source/period")
    rows=obj["runs"];keys=[tuple(r["key"]) for r in rows]
    need(keys==D["keys"](p) and all(r["source"] in obj["sources"] for r in rows),"incomplete template census")
    for r in rows:
        c=r["counts"]
        need(set(c)=={"left","right","queries","joined","hits"} and c["hits"]==0 and min(c.values())>=0,"unexpected counts")
        t,a,b=r["key"]
        text=f"complete {p} {t} {a} {b} left {c['left']} right {c['right']} queries {c['queries']} joined {c['joined']} hits 0\n"
        need(sha256(text.encode()).hexdigest()==r["stdout_sha256"],"wrong receipt digest")
    return len(rows),sum(r["counts"]["joined"] for r in rows)


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--p",required=True,type=int,choices=(53,59))
    ap.add_argument("--collect",nargs="+",type=Path);ap.add_argument("--binary",type=Path)
    ap.add_argument("--receipt",type=Path)
    args=ap.parse_args()
    path=args.receipt or HERE/f"three-direct-{args.p}.json"
    if args.collect:
        obj=gather(args.p,args.collect);verify(obj);path.write_text(json.dumps(obj,indent=2)+"\n")
    obj=json.loads(path.read_text());need(obj["period"]==args.p,"wrong receipt")
    n,k=verify(obj)
    if args.binary:
        for row in obj["runs"]:
            argv=[str(args.binary.resolve()),str(args.p),*map(str,row["key"]),str(row["seam"])]
            output=subprocess.run(argv,text=True,capture_output=True,check=True).stdout
            need(D["summary"](output,args.p,row["key"])==row["counts"] and
                 sha256(output.encode()).hexdigest()==row["stdout_sha256"],"full replay differs")
    print("period",args.p,"all balanced templates",n,"all-lag candidate completions",k,"pairs",0)
