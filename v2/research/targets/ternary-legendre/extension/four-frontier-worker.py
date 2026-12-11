"""Solve one oriented four-edit template with a single process and a resumable checkpoint."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import fcntl
import json
import os
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
join=runpy.run_path(str(HERE/"four-frontier-join.py"))
base=join["base"]
require=join["require"]


def encode(data):
    return json.dumps(data,sort_keys=True,separators=(",",":")).encode()


def atomic_json(path,data):
    with NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        name=Path(stream.name)
        try:
            stream.write(encode(data)+b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            name.unlink(missing_ok=True)
            raise
    try:
        os.replace(name,path)
    finally:
        name.unlink(missing_ok=True)


@contextmanager
def single_writer(path):
    with path.open("a") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("another worker owns this output path") from error
        yield


class Witness(Exception):
    """A true pair can be returned as soon as the independent integer check passes."""
    def __init__(self,words,pins):
        super().__init__("exact pair")
        self.words=words
        self.pins=pins


def exact_witness(p,shape,phase,word,pins):
    zero,one=word
    require(min(zero,one)>=0 and (zero|one)<1<<p and zero&one==0,"invalid ternary masks")
    x=[0 if zero>>i&1 else 1 if one>>i&1 else 2 for i in range(p)]
    y=x.copy()
    for i,v in zip(base["positions"](shape),phase):
        a,b=base["ARROWS"][int(v)]
        require(x[i]==a,"wrong prescribed digit")
        y[i]=b
    require(all(x[i]==y[i]==d for i,d in pins),"wrong pinned digit")
    h=(p+1)//3
    require(all(sorted(w.count(i) for i in range(3))==[h-1,h,h] for w in (x,y)),"unbalanced witness")
    for j in range(1,p):
        counts=Counter((w[i]-w[(i-j)%p])%3 for w in (x,y) for i in range(p))
        require([counts[i] for i in range(3)]==[2*h-2,2*h,2*h],"wrong integer lag")
    return ["".join(map(str,x)),"".join(map(str,y))]


def solve(args):
    binary=args.binary.resolve()
    p,shape,phase=args.p,args.shape,args.phase
    require(shape in base["all_shapes"](p) and tuple(map(int,phase)) in base["templates"](p,shape),
            "use a canonical balanced support and orientation")
    output=args.output.resolve()
    work=output.with_name(output.name+".work.json")
    parameters={"schema":1,"p":p,"shape":shape,"phase":phase,"binary_sha256":sha256(binary.read_bytes()).hexdigest(),
                "max_left":args.max_left,"max_right":args.max_right}
    label={"p":p,"shape":shape,"phase":phase}
    fixed=set(base["positions"](shape))
    with single_writer(output.with_name(output.name+".lock")):
        if work.exists():
            envelope=json.loads(work.read_text())
            state=envelope["state"]
            require(envelope["sha256"]==sha256(encode(state)).hexdigest(),"damaged checkpoint")
            require(state["parameters"]==parameters,"different binary, template, or limits in checkpoint")
        else:
            require(not output.exists(),"output already exists without a matching checkpoint")
            state={"parameters":parameters,"nodes":{}}
        def save():
            atomic_json(work,{"sha256":sha256(encode(state)).hexdigest(),"state":state})
        @lru_cache(None)
        def plan(sites):
            command=[str(binary),str(p),shape,phase,"plan",*(f"{i}=0" for i in sites)]
            fields=subprocess.run(command,text=True,capture_output=True,check=True).stdout.split()
            require(len(fields)==4 and fields[0]=="plan","malformed partition forecast")
            return tuple(map(int,fields[1:]))
        def search(pins):
            token="/".join(f"{i}={d}" for i,d in pins)
            pinned=tuple(sorted(i for i,d in pins))
            record=state["nodes"].get(token)
            if record is None:
                mask,left,right=plan(pinned)
                if left<=args.max_left and right<=args.max_right:
                    try:
                        counts,words=join["run"](binary,p,shape,phase,mask,pins)
                    except subprocess.CalledProcessError as error:
                        if "cap exceeded" not in error.stderr and "table too large" not in error.stderr:
                            raise
                    else:
                        record={"counts":counts,"words":[list(w) for w in sorted(words)]}
                if record is None:
                    free=sorted(set(range(p))-fixed-set(pinned))
                    require(bool(free),"partition limits too small even for a fully fixed word")
                    def price(i):
                        _,a,b=plan(tuple(sorted((*pinned,i))))
                        return 1.7*a+b+12*max(0,a-4000000),i
                    record={"pin":min(free,key=price)}
                state["nodes"][token]=record
                save()
            if "counts" in record:
                require(record["counts"][-1]==len(record["words"]),"inconsistent cached hit count")
                if record["words"]:
                    pairs=[exact_witness(p,shape,phase,w,pins) for w in record["words"]]
                    raise Witness(pairs,pins)
                leaf={"counts":record["counts"]}
                join["verify_tree"](label,leaf,None,pins)
                return leaf
            i=record["pin"]
            require(0<=i<p and i not in fixed and i not in pinned,"invalid split")
            return {"pin":i,"children":[search((*pins,(i,d))) for d in range(3)]}
        try:
            tree=search(())
            result={**label,"tree":tree}
            joined=join["verify_tree"](result,tree,None)
            print("excluded",p,shape,phase,joined,"balanced parity joins")
        except Witness as witness:
            result={**label,"result":"witness","pins":witness.pins,"pairs":witness.words}
            print("exact pair",p,shape,phase,len(witness.words))
        atomic_json(output,result)


def replay(args):
    row=json.loads(args.output.read_text())
    require((row["p"],row["shape"],row["phase"])==(args.p,args.shape,args.phase),"wrong template in receipt")
    if row.get("result")=="witness":
        require(bool(row["pairs"]),"empty witness list")
        for x,y in row["pairs"]:
            require(len(x)==len(y)==args.p and set(x+y)<=set("012"),"invalid ternary strings")
            masks=[sum(1<<i for i,c in enumerate(x) if c==v) for v in "01"]
            require(exact_witness(args.p,args.shape,args.phase,masks,row["pins"])==[x,y],"wrong paired words")
        print("verified",len(row["pairs"]),"exact pairs")
    else:
        joined=join["verify_tree"](row,row["tree"],args.binary.resolve())
        print("replayed",joined,"balanced parity joins and zero pairs")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("p",type=int,choices=(5,11,53,59))
    parser.add_argument("shape")
    parser.add_argument("phase")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--replay",action="store_true",help="independently verify the completed output")
    parser.add_argument("--max-left",type=int,default=5900000)
    parser.add_argument("--max-right",type=int,default=170000000)
    args=parser.parse_args()
    if min(args.max_left,args.max_right)<1:parser.error("partition limits must be positive")
    if args.replay:replay(args)
    else:solve(args)
