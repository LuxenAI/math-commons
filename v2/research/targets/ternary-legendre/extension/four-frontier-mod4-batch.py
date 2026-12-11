"""Continue only the period-59 templates absent from the published exclusion union."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
solver=runpy.run_path(str(HERE/"four-frontier-mod4.py"))
coverage=runpy.run_path(str(HERE/"four-frontier-coverage.py"))
worker=runpy.run_path(str(HERE/"four-frontier-worker.py"))
require=solver["require"]
positions=solver["short"]["positions"]
encode=worker["encode"]


def pending():
    with TemporaryDirectory() as d:
        path=Path(d)/"pending.json"
        coverage["count"](59,path)
        rows=json.loads(path.read_text())["unresolved"]
    return sorted(((59,r["shape"],r["phase"]) for r in rows),key=order)


def order(label):
    return label[0],positions(label[1])[-1],label[1],label[2]


def binaries(directory):
    return tuple((directory/("four-frontier-"+suffix)).resolve()
                 for suffix in ("join","mod4","mod4-fast"))


def plan(paths,label,pins):
    seed,plain,_=paths
    args=list(map(str,label))
    fixed=[f"{j}={d}" for j,d in pins]
    def invoke(binary,*params):
        row=subprocess.check_output([str(binary),*args,*params,*fixed],text=True).split()
        require(row[0]=="plan","missing partition estimate")
        return row[1:]
    first=invoke(seed,"plan")[0]
    second=invoke(plain,first,"improve")[0]
    options=[]
    for m in sorted({first,second}):
        row=invoke(plain,m,"profile")
        require(row[0]==m,"incorrect profile mask")
        left,right,a,b=map(float,row[1:])
        # Keep the decimal mask string intact. A 59-bit mask may exceed binary64 precision.
        cost=.2*(a+b)+1.7*left+right+20*max(0,left-4e6)
        options.append((cost,int(m),left,right,a+b))
    _,mask,left,right,nodes=min(options)
    return mask,left<=6800000 and right<=60000000 and nodes<2.5e9


def split_site(paths,label,pins,mask):
    p,shape,phase=label
    fixed=[f"{j}={d}" for j,d in pins]
    free=set(range(p))-set(positions(shape))-{i for i,d in pins}
    require(free,"no free site for further subdivision")
    def price(i):
        m=mask&~(1<<i)
        args=[str(paths[1]),str(p),shape,phase,str(m),"plan",*fixed,f"{i}=0"]
        row=subprocess.check_output(args,text=True).split()
        require(row[:2]==["plan",str(m)],"incorrect subdivision mask")
        l,r=map(float,row[2:])
        return l+r+12*max(l-4e6,0),i
    return min(free,key=price)


def state_path(work,label):
    return work/("-".join(map(str,label))+".json")


def read(path,label):
    if not path.exists():return None
    saved=json.loads(path.read_text())
    state=saved["state"]
    require(saved["sha256"]==sha256(encode(state)).hexdigest(),"damaged checkpoint")
    require(state["schema"]==1 and state["label"]==list(label),"wrong checkpoint label")
    require("pairs" not in state,"exact witness recorded in "+str(path))
    tree=state["tree"]
    def complete(node,pins):
        if node is None:return False
        if "counts" in node:
            require(set(node)=={"counts"},"ambiguous leaf")
            solver["verify_tree"](*label,node,pins,None)
            return True
        i=node["pin"]
        require(type(i) is int and 0<=i<label[0] and i not in positions(label[1])
                and all(i!=j for j,d in pins) and len(node["children"])==3,"invalid checkpoint split")
        return all([complete(ch,(*pins,(i,d))) for d,ch in enumerate(node["children"])])
    return state,complete(tree,())


def solve(paths,work,label):
    path=state_path(work,label)
    with worker["single_writer"](path.with_suffix(".lock")):
        old=read(path,label)
        if old and old[1]:return
        state=old[0] if old else {"schema":1,"label":list(label),"tree":None}
        def save():
            worker["atomic_json"](path,{"state":state,"sha256":sha256(encode(state)).hexdigest()})
        def visit(parent,key,pins):
            node=parent[key]
            if node is None:
                mask,attempt=plan(paths,label,pins)
                if attempt or len(pins)==label[0]-4:
                    try:
                        counts,hits=solver["run"](paths[2],*label,mask,pins,timeout=100)
                    except subprocess.TimeoutExpired:
                        pass
                    except subprocess.CalledProcessError as error:
                        if "left cap exceeded" not in error.stderr:raise
                    else:
                        if hits:
                            state["pairs"]=[worker["exact_witness"](*label,w,pins) for w in sorted(hits)]
                            state["pins"]=pins
                            save()
                            raise ArithmeticError("exact witness recorded in "+str(path))
                        parent[key]={"counts":counts}
                        solver["verify_tree"](*label,parent[key],pins,None)
                        save()
                        return
                i=split_site(paths,label,pins,mask)
                node=parent[key]={"pin":i,"children":[None]*3}
                save()
            if "counts" in node:return
            for digit in range(3):
                visit(node["children"],digit,(*pins,(node["pin"],digit)))
        visit(state,"tree",())
        require(read(path,label)[1],"incomplete after search")


def main(args):
    labels=pending()
    args.work.mkdir(parents=True,exist_ok=True)
    paths=binaries(args.bin_dir) if args.bin_dir else None
    selected=[k for k in labels if int(sha256(encode(k)).hexdigest(),16)%args.shards==args.index]
    done=[]
    launched=0
    for label in selected:
        path=state_path(args.work,label)
        found=read(path,label)
        if args.run and (not found or not found[1]) and (args.limit is None or launched<args.limit):
            solve(paths,args.work,label)
            launched+=1
            found=read(path,label)
            print("finished",*label,flush=True)
        if not found or not found[1]:continue
        tree=found[0]["tree"]
        solver["verify_tree"](*label,tree,(),paths[1] if args.replay else None)
        p,s,k=label
        done.append({"p":p,"shape":s,"phase":k,"tree":tree})
    print(len(labels),"open in repository,",len(selected),"selected,",len(done),"completed locally,",
          len(selected)-len(done),"remaining in selection")
    if args.output:
        source=HERE/"four-frontier-mod4.json"
        require(args.output.resolve()!=source.resolve(),"write the combined receipt outside the source")
        data=json.loads(source.read_text())
        data["rows"].extend(done)
        data["rows"].sort(key=lambda r:order((r["p"],r["shape"],r["phase"])))
        body=json.dumps(data,separators=(",",":")).replace('},{"p"', '},\n{"p"')+"\n"
        args.output.write_text(body)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--bin-dir",type=Path)
    parser.add_argument("--run",action="store_true",help="solve pending templates serially")
    parser.add_argument("--limit",type=int,help="maximum new templates this run")
    parser.add_argument("--shards",type=int,default=1)
    parser.add_argument("--index",type=int,default=0)
    parser.add_argument("--replay",action="store_true",help="repeat local leaves using the plain solver")
    parser.add_argument("--output",type=Path,help="export the original receipt plus completed local trees")
    a=parser.parse_args()
    if not 0<=a.index<a.shards:parser.error("require 0 <= index < shards")
    if a.limit is not None and a.limit<1:parser.error("require a positive limit")
    if (a.run or a.replay) and not a.bin_dir:parser.error("--run and --replay require --bin-dir")
    if a.output and a.shards!=1:parser.error("omit sharding options to collect all results")
    main(a)
