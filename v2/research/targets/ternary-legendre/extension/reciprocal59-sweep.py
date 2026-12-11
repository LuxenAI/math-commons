"""Replay the completion test on each short orbit from a verified centered-code catalog."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import tempfile

SUMMARY=re.compile(r"trace nullity (\d+) groups (\d+) signs (\d+) profiles (\d+) systems (\d+) soluble (\d+) field fillings (\d+) nonzero (\d+) balanced (\d+) exact (\d+)")
FIELD="nullity groups signs profiles systems soluble fillings nonzero balanced exact".split()
HEADER=re.compile(r"missing-root sum (-?\d+) delta sum (-?\d+) principal orientation groups (\d+) principal signs (\d+) trace rank (\d+) nullity (\d+)")
GROUP=re.compile(r"group (\d+) signs (\d+) trace profiles (\d+) lifted (\d+) balanced (\d+)")


def need(x,why):
    if not x: raise ValueError(why)


def digest(path):
    h=sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):h.update(block)
    return h.hexdigest()


@lru_cache(None)
def group_audit():
    src=Path(__file__).resolve().with_name("reciprocal59-lift-review.py")
    spec=spec_from_file_location("independent_lift_review",src)
    mod=module_from_spec(spec);spec.loader.exec_module(mod)
    return mod


@lru_cache(None)
def expected(center,low,high):
    return group_audit().expected_groups(center,low,high)


def parse(out,err,mask):
    with out.open() as f:
        summaries=[list(map(int,m.groups())) for line in f if (m:=SUMMARY.fullmatch(line.strip()))]
    need(len(summaries)==1,"missing/duplicated complete-orbit summary")
    rec=dict(zip(FIELD,summaries[0]))
    with err.open() as f:
        m=HEADER.fullmatch(next(f,"").strip())
        need(m is not None,"unexpected principal constraint header")
        h=list(map(int,m.groups()))
        counts=[];used={}
        for line in f:
            g=GROUP.fullmatch(line.strip())
            need(g is not None,"unknown orbit group detail")
            g,sg,pr,li,ba=map(int,g.groups())
            need(g not in used and pr==1<<rec["nullity"],"partial/repeated trace group")
            counts.append((sg,pr,li,ba));used[g]=sg
    required_nullity,groups=expected(*mask)
    need(used==groups and rec["nullity"]==required_nullity,"missing, extraneous or miscounted orientation group")
    need(rec["nullity"]==h[-1] and rec["groups"]==len(used) and rec["groups"]<=h[2] and rec["signs"]<=h[3],"trace/principal coverage")
    need((sum(a for a,b,c,d in counts),sum(b for a,b,c,d in counts),
          sum(a*b for a,b,c,d in counts),sum(c for a,b,c,d in counts),sum(d for a,b,c,d in counts))==
         tuple(rec[k] for k in ("signs","profiles","systems","soluble","balanced")),"inconsistent leaf sums")
    need(rec["exact"]<=rec["balanced"]<=rec["nonzero"]<=rec["fillings"],"invalid filtering counts")
    return dict(principal={"missing_sum":h[0],"delta_sum":h[1],"groups":h[2],"signs":h[3],"rank":h[4]},
                **rec,stdout_sha256=digest(out),groups_sha256=digest(err))


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path);p.add_argument("catalog",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--from-weight",type=int,required=True);p.add_argument("--to-weight",type=int,required=True)
    args=p.parse_args()
    need(1<=args.from_weight<=args.to_weight<=59,"weight range")
    src=Path(__file__).resolve().with_name("reciprocal59-completion.cpp")
    pin={"source_sha256":digest(src),"catalog_sha256":digest(args.catalog),"executable_sha256":digest(args.binary)}
    catalog=args.catalog.read_text().splitlines();reps=set(); coverage={}
    for s in catalog:
        cols=s.split()
        if cols[0]=="rep":reps.add(tuple(map(int,cols[1:])))
        elif cols[0]=="count":
            c,k,v=map(int,cols[1:]);coverage[2*k+c]=v
    reps=sorted(r for r in reps if args.from_weight<=r[0]<=args.to_weight)
    for w in range(args.from_weight,args.to_weight+1):
        need(sum(r[-1] for r in reps if r[0]==w)==coverage[w],"input orbit coverage")
    args.output.mkdir(exist_ok=True,parents=True)
    totals={}
    for w,c,a,b,period in reps:
        name=f"{w}-{c}-{a}-{b}";dest=args.output / (name+".json")
        stdout=args.output/(name+".out");stderr=args.output/(name+".groups")
        if dest.exists():
            data=json.loads(dest.read_text())
            need(all(data.get(k)==v for k,v in pin.items()),"stale pinned orbit")
            need(data["result"]==parse(stdout,stderr,(c,a,b)),"invalid resumed receipt")
        else:
            with tempfile.TemporaryDirectory(dir=args.output) as tmp:
                op,ep=Path(tmp)/"stdout",Path(tmp)/"groups"
                with op.open("wb") as o,ep.open("wb") as e:
                    subprocess.run([str(args.binary.resolve()),"--word",str(c),str(a),str(b)],stdout=o,stderr=e,check=True)
                result=parse(op,ep,(c,a,b))
                data={**pin,"mask":[w,c,a,b,period],"result":result}
                j=Path(tmp)/"receipt";j.write_text(json.dumps(data,sort_keys=True)+"\n")
                op.replace(stdout);ep.replace(stderr);j.replace(dest)
        need(data["mask"]==[w,c,a,b,period],"wrong resumed mask")
        stats=totals.setdefault(w,Counter())
        stats["orbits"]+=1
        for k in ("signs","systems","soluble","fillings","nonzero","balanced","exact"):stats[k]+=data["result"][k]
        print(name,dict(stats),flush=True)
    print("complete",json.dumps(totals,sort_keys=True),flush=True)


if __name__=="__main__":main()
