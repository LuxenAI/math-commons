"""Check independent small-lag controls and replay the disjoint-coordinate joins."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
base=runpy.run_path(str(HERE/"four-progressions.py"))
require=base["require"]


def run(binary,p,shape,phase,mask,pins=()):
    cmd=[str(binary),str(p),shape,phase,str(mask),*(f"{i}={v}" for i,v in pins)]
    lines=subprocess.run(cmd,check=True,text=True,capture_output=True).stdout.splitlines()
    require(bool(lines),"empty join")
    fields=lines[-1].split()
    require(len(fields)==10 and fields[:4]==["complete",str(p),shape,phase],"incorrect record")
    counts=list(map(int,fields[4:]))
    words=set()
    for line in lines[:-1]:
        f=line.split()
        require(len(f)==6 and f[:4]==["pair",str(p),shape,phase],"incorrect word")
        words.add(tuple(map(int,f[-2:])))
    require(len(words)==len(lines)-1==counts[-1],"incorrect pair count")
    return counts,words


def brute(p,shape,key):
    sites=base["positions"](shape)
    free=sorted(set(range(p))-set(sites))
    h=(p+1)//3
    x=[0]*p
    y=x.copy()
    for i,k in zip(sites,key):
        x[i],y[i]=base["ARROWS"][k]
    joined=pairs=0
    outputs=set()
    by_first=[0,0,0]
    for digits in product(range(3),repeat=len(free)):
        for i,z in zip(free,digits):
            x[i]=y[i]=z
        if any(sorted(w.count(j) for j in range(3))!=[h-1,h,h] for w in (x,y)):
            continue
        exact=True
        for j in range(1,p):
            a=[0,0,0]
            for w in (x,y):
                for i,v in enumerate(w):
                    a[(v-w[(i-j)%p])%3]+=1
            if any(t%2 for t in a):
                break
            if a!=[2*h-2,2*h,2*h]:
                exact=False
        else:
            joined+=1
            by_first[digits[0]]+=1
            if exact:
                pairs+=1
                outputs.add(tuple(sum(1<<i for i,v in enumerate(x) if v==t) for t in (0,1)))
    require(len(outputs)==pairs,"duplicate brute solution")
    return joined,outputs,by_first


def controls(binary):
    n=joins=pairs=0
    for p in (5,11):
        for shape in base["all_shapes"](p):
            sites=base["positions"](shape)
            free=sorted(set(range(p))-set(sites))
            keys=base["templates"](p,shape)
            for key in [*keys[::(1 if p==5 else 4)],(0,0,0,0)]:
                phase=base["packed_key"](key)
                joined,words,by_first=brute(p,shape,key)
                for mask in (0,sum(1<<i for i in free),sum(1<<i for i in free[::2]),"auto"):
                    counts,found=run(binary,p,shape,phase,mask)
                    require((counts[-2],found)==(joined,words),"small output mismatch")
                recovered=set()
                for digit in range(3):
                    counts,found=run(binary,p,shape,phase,"auto",[(free[0],digit)])
                    require(counts[-2]==by_first[digit] and not recovered&found,"pin mismatch")
                    recovered.update(found)
                require(recovered==words,"incomplete fixed-site partition")
                n+=1
                joins+=joined
                pairs+=len(words)
    require(pairs>0 and joins>pairs,"controls failed to discriminate")
    print(f"{n} control templates, {joins} compositional parity joins, {pairs} genuine pairs")


def verify_tree(row,node,binary,pins=()):
    p,shape,phase=row["p"],row["shape"],row["phase"]
    free=set(range(p))-set(base["positions"](shape))-{i for i,v in pins}
    if "counts" in node:
        require(set(node)=={"counts"},"malformed search leaf")
        c=node["counts"]
        require(len(c)==6 and all(type(x) is int and x>=0 for x in c),"invalid counts")
        mask,rank,left,right,joined,hits=c
        require(mask < 1<<p and all(i in free for i in range(p) if (mask>>i)&1),"invalid left partition")
        require(rank<=p-1 and 0<=hits<=joined<=left*right and hits==0,"invalid zero-pair certificate")
        if binary:
            got,words=run(binary,p,shape,phase,mask,pins)
            require(got==c and not words,"join receipt mismatch")
        return joined
    require(set(node)=={"pin","children"} and node["pin"] in free,"invalid fixed-site subdivision")
    require(len(node["children"])==3,"missing fixed digit")
    return sum(verify_tree(row,ch,binary,(*pins,(node["pin"],d))) for d,ch in enumerate(node["children"]))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--controls",type=Path)
    parser.add_argument("--replay",type=Path)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--shape")
    args=parser.parse_args()
    if args.controls:controls(args.controls.resolve())
    if args.check or args.replay:
        data=json.loads((HERE/"four-frontier-join.json").read_text())
        seen=set()
        total=rows=0
        for row in data["rows"]:
            p,shape,phase=row["p"],row["shape"],row["phase"]
            identity=(p,shape,phase)
            require(identity not in seen,"duplicate template")
            seen.add(identity)
            require(p in (53,59) and shape in base["all_shapes"](p),"noncanonical support")
            require(tuple(map(int,phase)) in base["templates"](p,shape),"noncanonical changes")
            if (args.p and args.p!=p) or (args.shape and args.shape!=shape):continue
            total+=verify_tree(row,row["tree"],args.replay.resolve() if args.replay else None)
            rows+=1
            if args.replay:print("verified",p,shape,phase,flush=True)
        require(rows>0,"empty selection")
        print(f"{rows} listed templates, {total} balanced parity joins, zero pairs")


if __name__=="__main__":
    main()
