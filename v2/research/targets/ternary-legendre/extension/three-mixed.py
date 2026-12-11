"""Independent small controls and complete receipt replay for the three-change join."""
import argparse
import json
from hashlib import sha256
from itertools import product
from pathlib import Path
import runpy
import subprocess


DIRECTORY = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def brute(p, key):
    t,a,b=key
    h=(p+1)//3
    # The three positive-oriented changes are 0->1, 2->0, and 1->2.
    arrows=((0,1),(2,1),(2,0),(1,0),(1,2),(0,2))
    sites=(0,1,t)
    unchanged=[j for j in range(p) if j not in sites]
    x=[0]*p
    y=[0]*p
    for j,e in zip(sites,(0,a,b)):
        x[j],y[j]=arrows[e]
    span,d,_=min((max((k*(s-j))%p for s in sites),k,order)
                 for k in range(1,p) for order,j in enumerate(sites))
    lag1=pow(d,-1,p)
    early={min(l%p,-l%p) for l in (lag1,2*lag1)}
    target=[2*h-2,2*h,2*h]
    pairs=set()
    joined=0
    for digits in product(range(3),repeat=len(unchanged)):
        for j,v in zip(unchanged,digits):
            x[j]=y[j]=v
        if any(sorted(w.count(i) for i in range(3))!=[h-1,h,h] for w in (x,y)):
            continue
        exact=True
        for l in range(1,(p+1)//2):
            counts=[0,0,0]
            for w in (x,y):
                for j in range(p):
                    counts[(w[(j+l)%p]-w[j])%3]+=1
            if any(n%2 for n in counts) or (l in early and counts!=target):
                break
            exact &= counts==target
        else:
            joined+=1
            if exact:
                pairs.add(tuple(sum(1<<j for j in range(p) if x[j]==v) for v in (0,1)))
    return joined,pairs


def run(binary,p,key,seam):
    command=[str(binary),*map(str,(p,*key,seam))]
    result=subprocess.run(command,text=True,check=True,capture_output=True)
    lines=result.stdout.splitlines()
    require(bool(lines),"empty result")
    last=lines[-1].split()
    require(last[:5]==["complete",*map(str,(p,*key))] and
            last[5::2]==["left","right","queries","joined","hits"],"incomplete/wrong result")
    counts=list(map(int,last[6::2]))
    pairs=set()
    for line in lines[:-1]:
        fields=line.split()
        require(len(fields)==7 and fields[:5]==["pair",*map(str,(p,*key))],"wrong witness")
        pairs.add(tuple(map(int,fields[5:])))
    require(len(lines)-1==len(pairs)==counts[-1],"inconsistent witness count")
    return counts,pairs


def controls(binary):
    total_joined=total_hits=0
    for p in (5,11):
        # At 5 cover all phases and positions. At 11 include mixed, two-letter,
        # reciprocal, nonreciprocal and unbalanced patterns with different centers.
        keys=([(t,a,b) for t in range(2,p) for a,b in product(range(6),repeat=2)]
              if p==5 else [(t,a,b) for t in (2,3,5,7,9) for a,b in ((1,3),(2,4),(3,0),(1,4),(0,0))])
        for key in keys:
            target,pairs=brute(p,key)
            for seam in {0,((p-1)//2-1)//2}:
                counts,observed=run(binary,p,key,seam)
                require((counts[-2],observed)==(target,pairs),f"small control failed at {p} {key} {seam}")
            total_joined+=target
            total_hits+=len(pairs)
    require(total_hits>0 and total_joined>total_hits,"insensitive small controls")
    print("controls passed",total_joined,"joined words,",total_hits,"exact pairs")


def baseline_keys():
    baseline=runpy.run_path(str(DIRECTORY/"three-changes53.py"))
    expected=set()
    for p in (53,59):
        keys=baseline["templates"](p)
        local=baseline["check"](p,keys,baseline["WITNESS_PRIMES"][p])
        projected=set(baseline["PROJECTED_PRIMES"][p])
        if p==53:
            projected.add((5,3,1))
        for key in keys:
            if (key not in local and key not in projected and (key[1]%3 or key[2]%3)
                    and not baseline["reciprocal"](p,key)):
                expected.add((p,*key))
    return expected


def replay(binary,selected):
    receipt=json.loads((DIRECTORY/"three-mixed.json").read_text())
    require(receipt["schema"]==1,"unsupported receipt")
    release=(DIRECTORY/"three-mixed.cpp").read_bytes()
    require(sha256(release).hexdigest()==receipt["sources"]["hash"],"release source digest mismatch")
    keep=True
    sorted_source=[]
    for line in release.splitlines(keepends=True):
        if line.startswith(b"#ifdef THREE_MIXED_HASH"):
            keep=False
        elif line.startswith((b"#else",b"#endif")):
            keep=True
        elif keep:
            sorted_source.append(line)
    require(sha256(b"".join(sorted_source)).hexdigest()==receipt["sources"]["sorted"],
            "predecessor source digest mismatch")
    rows=receipt["runs"]
    require(all(r["index"] in receipt["sources"] for r in rows),"unknown index")
    labels={(r["p"],*r["key"]) for r in rows}
    require(len(labels)==len(rows) and labels==baseline_keys(),"incomplete baseline coverage")
    for r in rows:
        if selected and selected!=r["p"]:
            continue
        counts,pairs=run(binary,r["p"],r["key"],r["seam"])
        require(counts==r["counts"] and not pairs,"receipt mismatch")
        print("verified",r["p"],*r["key"],"joined",counts[-2],flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("--controls",action="store_true")
    parser.add_argument("--replay",action="store_true")
    parser.add_argument("--p",type=int,choices=(53,59))
    args=parser.parse_args()
    if not (args.controls or args.replay):
        parser.error("select --controls or --replay")
    binary=args.binary.resolve()
    if args.controls:
        controls(binary)
    if args.replay:
        replay(binary,args.p)
