"""Collect full weights from a sweep, check the receipt, or compare a fresh machine's replay."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
CAT=HERE/"reciprocal59-code-data.txt"
SRC=HERE/"reciprocal59-completion.cpp"
DEFAULT=HERE/"reciprocal59-lift-receipt.json"
spec=spec_from_file_location("scope",HERE/"reciprocal59-sweep.py")
sweep=module_from_spec(spec);spec.loader.exec_module(sweep)


def need(x,why):
    if not x:raise ValueError(why)


def wordlist(lo,hi,catalog):
    masks=sorted(tuple(map(int,s.split()[1:])) for s in catalog.read_text().splitlines() if s.startswith("rep "))
    cap=max(m[0] for m in masks)
    need(1<=lo<=hi<=cap,"weight range outside the supplied mask catalog")
    if catalog.resolve()!=CAT.resolve():
        code=runpy.run_path(str(HERE/"reciprocal59-code.py"))
        code["verify"](catalog,HERE/"reciprocal59-code-dual.txt",cap,code["source"]().col_table())
    return [list(x) for x in masks if lo<=x[0]<=hi]


def calc(entries):
    totals={}
    for row in entries:
        w=str(row["mask"][0]);x=row["result"];t=totals.setdefault(w,Counter())
        t["orbits"]+=1
        for k in ("signs","profiles","systems","soluble","fillings","nonzero","balanced","exact"):t[k]+=x[k]
    return {w:dict(t) for w,t in totals.items()}


def get(directory,masks,catalog):
    out=[];execs=set()
    for m in masks:
        w,c,a,b,_=m;name=f"{w}-{c}-{a}-{b}"
        r=json.loads((directory/(name+".json")).read_text())
        need(r["mask"]==m and r["source_sha256"]==sweep.digest(SRC) and r["catalog_sha256"]==sweep.digest(catalog),"receipt pins")
        result=sweep.parse(directory/(name+".out"),directory/(name+".groups"),(c,a,b))
        need(r["result"]==result,"group totals")
        execs.add(r["executable_sha256"]);out.append({"mask":m,"result":result})
    need(len(execs)==1,"mixed binaries within one replay")
    return out,execs.pop()


def verify(data,catalog):
    need(data["source_sha256"]==sweep.digest(SRC) and data["catalog_sha256"]==sweep.digest(catalog),"wrong producer or mask catalog")
    masks=wordlist(*data["weight_range"],catalog);rows=data["orbits"]
    need([r["mask"] for r in rows]==masks and data["totals"]==calc(rows),"missing mask or sum")
    for r in rows:
        x=r["result"]
        need(x["systems"]==(x["signs"]<<x["nullity"]) and x["profiles"]==(x["groups"]<<x["nullity"]),"partial trace coverage")
        need(all(len(x[k])==64 and len(bytes.fromhex(x[k]))==32 for k in ["stdout_sha256","groups_sha256"]),"invalid output digests")
    return masks


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--receipt",type=Path,default=DEFAULT)
    p.add_argument("--catalog",type=Path,default=CAT,help="complete direct code census through the desired weight")
    p.add_argument("--collect",type=Path,help="collect from a completed sweep directory")
    p.add_argument("--replay",type=Path,help="compare the receipt to fresh per-orbit outputs")
    p.add_argument("--weights",nargs=2,type=int,metavar=("FROM","THROUGH"))
    a=p.parse_args()
    if a.collect:
        need(a.weights and 1<=a.weights[0]<=a.weights[1]<=59,"invalid weight range")
        need(a.receipt.resolve()!=a.catalog.resolve(),"invalid output")
        need(a.catalog.resolve()==CAT.resolve() or a.receipt.resolve()!=DEFAULT.resolve(),"select the new receipt explicitly")
        ents,exe=get(a.collect,wordlist(*a.weights,a.catalog),a.catalog)
        data={"weight_range":a.weights,"source_sha256":sweep.digest(SRC),"catalog_sha256":sweep.digest(a.catalog),
              "producer_executable_sha256":exe,"totals":calc(ents),"orbits":ents}
        verify(data,a.catalog);a.receipt.write_text(json.dumps(data,indent=2)+"\n")
    else:
        need(a.weights is None,"weights are specified only when collecting")
        data=json.loads(a.receipt.read_text());masks=verify(data,a.catalog)
        if a.replay:
            entries,_=get(a.replay,masks,a.catalog)
            need(entries==data["orbits"],"different replay output")
    print(json.dumps(data["totals"],sort_keys=True))
