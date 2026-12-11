"""Verify the 16 grouped length-53 intervals against the whole norm stream."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


def need(ok, why):
    if not ok:
        raise ValueError(why)


def verify_receipt():
    data=json.loads(Path(__file__).with_name("affine53-grouped.json").read_text())
    pos=0; result=Counter()
    for i,r in enumerate(data["intervals"]):
        last=min((i+1)*64*32768,32971002)
        need(r["start"]==pos==i*32768*64 and r["stop"]==last>pos
             and sum(r["groups"].values())==last-pos,"interval coverage")
        result.update(r["groups"])
        pos=last
    need(len(data["intervals"])==16 and pos==data["rows"]==sum(result.values())==32971002
         and dict(result)==data["counts"] and result["pass"]==12605978
         and data["input"]=="6d59404ecf38d5d8f2916516370fd3e0f1a3cd991a1d96986030b115520303ce",
         "wrong overall accounting")
    return data


def verify_files(data,source,folder):
    overall=sha256()
    with source.open("rb") as src:
        for r in data["intervals"]:
            h=sha256(); left=29*(r["stop"]-r["start"])
            while left:
                chunk=src.read(min(left,1<<20))
                need(bool(chunk),"incomplete norm file")
                left-=len(chunk); h.update(chunk); overall.update(chunk)
            need(h.hexdigest()==r["input"],"wrong interval input")
            h=sha256()
            with (folder/f"stripodd-{r['start']//32768}").open("rb") as fin:
                while b:=fin.read(1<<20):
                    h.update(b)
            need(h.hexdigest()==r["data"],"wrong grouped output")
        need(not src.read(1) and overall.hexdigest()==data["input"],"wrong full file")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--files",nargs=2,type=Path,metavar=("NORMS","GROUP_DIRECTORY"))
    a=p.parse_args(); result=verify_receipt()
    if a.files:verify_files(result,*a.files)
    print(result["rows"],"norms,",result["counts"]["pass"],"grouped survivors",
          "(files checked)" if a.files else "(receipt arithmetic only)")
