"""Resume or audit disjoint exact equality cuts. Python 3.9+ and C++17."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
SOURCE=("run-equality59.cpp","run-equality.cpp","winding-construction.cpp")
FIELDS=("cut","inputs","input_hash","joint","systems","maxfree","binary","physical","pairs")
VERSION=1


def require(test,message):
    if not test:raise ValueError(message)


def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(path):
    val=json.loads(path.read_bytes())
    require(set(val)=={"value","sha256"} and digest(packed(val["value"]))==val["sha256"],f"checksum failed at {path}")
    return val["value"]


def deposit(path,value):
    wrapper=packed({"value":value,"sha256":digest(packed(value))})+b"\n"
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(wrapper);f.flush();os.fsync(f.fileno())
            try:os.link(tmp,path)
            except FileExistsError:require(checked(path)==value,f"competing result at {path}")
            fd=os.open(str(path.parent),os.O_RDONLY)
            try:os.fsync(fd)
            finally:os.close(fd)
        finally:tmp.unlink()


def sources():
    return {s:digest((HERE/s).read_bytes()) for s in SOURCE}


def profile(word,t):
    p=len(word);d=[0,0,0]
    for j in range(p):d[(int(word[(j+t)%p])-int(word[j]))%3]+=1
    return d


def check_cut(meta,value,cut,checkwords=True):
    require(set(value)=={"run","counts","words","binary_sha256"} and value["run"]==digest(packed(meta)),"foreign cut")
    require(len(value["binary_sha256"])==64 and all(c in "0123456789abcdef" for c in value["binary_sha256"]),"invalid binary pin")
    c=value["counts"];p,size,r,z=meta["task"]
    require(set(c)==set(FIELDS) and c["cut"]==cut and c["inputs"]==meta["sizes"][cut],"bad cut coverage")
    require(all(type(v)==int and v>=0 for v in c.values()),"bad counts")
    require(c["joint"]<=c["inputs"]*meta["second"] and c["input_hash"]<1<<64,"impossible input counts")
    require(c["systems"]==(0 if meta["mode"]=="count" else (2 if size==(p+1)//3 else 1)*c["joint"]),"bad system count")
    require(c["pairs"]<=c["physical"]<=c["binary"] and c["maxfree"]<=36,"bad solution counts")
    words=value["words"]
    for tag,total in (("pair",c["pairs"]),("physical",min(8,c["physical"]))):
        require(sum(row[0]==tag for row in words)==total,"missing output rows")
    for tag,x,y in words:
        h=(p+1)//3
        require(tag in ("pair","physical") and len(x)==len(y)==p and set(x+y)<=set("012"),"bad word")
        if not checkwords:continue
        for w,runs in [(x,r),(y,z)]:
            require(w.count("0")==size and sorted(w.count(i) for i in "012")==[h-1,h,h],"bad mass")
            require(sum(ch=="0" and w[(j+1)%p]!="0" for j,ch in enumerate(w))==runs,"bad runs")
        target=True
        for t in range(1,p//2+1):
            d=[v+w for v,w in zip(profile(x,t),profile(y,t))]
            require(d[1]==d[2],"winding mismatch")
            target &= d==[2*h-2,2*h,2*h]
        if tag=="pair":require(target,"failed pair")


def validate_meta(meta,args):
    task=[args.p,args.size,args.r,args.z]
    require(meta["version"]==VERSION and meta["task"]==task and meta["mode"]==args.mode and meta["solver"]==args.solver,"different task")
    require(meta["sources"]==sources(),"different producer sources")
    require(len(meta["sizes"])==args.p//2*32 and all(type(v)==int and v>=0 for v in meta["sizes"]),"bad partition")
    require(sum(meta["sizes"])==meta["first"] and meta["second"]>0,"incomplete partition")


def inventory(folder,meta,checkwords=True):
    present={}
    for path in folder.glob("cut-*.json"):
        cut=int(path.name[4:-5]);require(path.name==f"cut-{cut:04d}.json" and 0<=cut<len(meta["sizes"]),"unexpected cut file")
        v=checked(path);check_cut(meta,v,cut,checkwords);present[cut]=v
    return present


def summarize(meta,present):
    counts=[v["counts"] for v in present.values()]
    totals={k:sum(c[k] for c in counts) for k in ("inputs","joint","systems","binary","physical","pairs")}
    totals["maxfree"]=max((c["maxfree"] for c in counts),default=0)
    complete=len(present)==len(meta["sizes"])
    if complete:require(totals["inputs"]==meta["first"],"input sum")
    print(json.dumps({"task":meta["task"],"cuts":len(present),"expected_cuts":len(meta["sizes"]),"complete":complete,**totals},sort_keys=True),flush=True)
    return complete


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["scan","audit"])
    for k in ("p","size","r","z"):parser.add_argument(k,type=int)
    parser.add_argument("--dir",type=Path,required=True)
    parser.add_argument("--binary",type=Path)
    parser.add_argument("--slice",default="0/1")
    parser.add_argument("--cuts",help="comma-separated exact cut IDs")
    parser.add_argument("--mode",choices=["count","solve"],default="solve")
    parser.add_argument("--solver",choices=["both","pass"],default="both")
    parser.add_argument("--partial",action="store_true")
    a=parser.parse_args();task=[a.p,a.size,a.r,a.z]
    folder=a.dir.resolve();total=a.p//2*32
    if a.action=="scan":folder.mkdir(exist_ok=True,parents=True)
    meta_path=folder/"coverage.json"
    meta=checked(meta_path) if meta_path.exists() else None
    if meta:validate_meta(meta,a)
    if a.action=="audit":
        require(meta,"missing coverage")
        complete=summarize(meta,inventory(folder,meta))
        require(a.partial or complete,"partial run; use --partial to inspect")
        return
    require(a.binary and a.binary.is_file(),"provide compiled --binary")
    binary=a.binary.resolve();pin=digest(binary.read_bytes())
    part,mod=map(int,a.slice.split("/"));require(0<=part<mod,"bad slice")
    want=set(range(part,total,mod))
    if a.cuts is not None:
        cuts=set(map(int,a.cuts.split(",")));require(cuts<=set(range(total)),"invalid cut");want &= cuts
    present=inventory(folder,meta,False) if meta else {}
    pending=sorted(want-present.keys())
    if not pending:
        require(meta,"no requested cuts");summarize(meta,present);return
    proc=subprocess.Popen([str(binary),*map(str,task),a.mode,a.solver],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    try:
        proc.stdin.write(" ".join(map(str,pending))+"\n");proc.stdin.close()
        header=proc.stdout.readline().split();size_row=proc.stdout.readline().split()
        require(len(header)==10 and header[0]=="meta" and size_row and size_row[0]=="sizes","missing coverage header")
        p,size,r,z,ncuts,first,second,hx,hy=map(int,header[1:])
        require(ncuts==total and [p,size,r,z]==task,"different enumeration")
        new={"version":VERSION,"task":task,"mode":a.mode,"solver":a.solver,"sources":sources(),"sizes":list(map(int,size_row[1:])),"first":first,"second":second,"first_hash":hx,"second_hash":hy}
        validate_meta(new,a);deposit(meta_path,new);meta=new
        print(f"coverage first={first} second={second} queued={len(pending)}",flush=True)
        cut=None;words=[];done=set();expected=set(pending)
        for line in proc.stdout:
            tok=line.split();require(tok,"empty output")
            if tok[0]=="begin":
                require(len(tok)==3 and cut is None,"unexpected start");cut=int(tok[1]);words=[]
                require(cut in expected-done and int(tok[2])==meta["sizes"][cut],"unrequested cut")
            elif tok[0] in ("physical","pair"):
                require(len(tok)==3 and cut is not None,"word outside cut");words.append(tok)
            else:
                require(tok[0]=="end" and cut is not None and len(tok)==len(FIELDS)+1,"invalid output")
                row=dict(zip(FIELDS,map(int,tok[1:])))
                v={"run":digest(packed(meta)),"counts":row,"words":words,"binary_sha256":pin}
                check_cut(meta,v,cut)
                deposit(folder/f"cut-{cut:04d}.json",v)
                print(f"cut {cut} inputs={row['inputs']} systems={row['systems']} pairs={row['pairs']}",flush=True)
                done.add(cut);cut=None
        require(proc.wait()==0 and cut is None and done==expected,"producer stopped before completing its assigned cuts")
        summarize(meta,inventory(folder,meta,False))
    finally:
        if proc.poll() is None:proc.terminate();proc.wait()


if __name__=="__main__":main()
