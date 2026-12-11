"""Exhaust a reproducible set of short primitive-zero differences at period 59."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
L=runpy.run_path(str(HERE/"asymmetric59-lift.py"))
def need(value,why):
    if not value:raise ValueError(why)

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def physical(pair):
    x=L["digits"](pair[:2],59);y=L["digits"](pair[2:],59)
    if any(sorted(Counter(row).values())!=[19,20,20] or min(row)<0 for row in (x,y)):return False
    for lag in range(1,59):
        d=Counter((w[(i+lag)%59]-w[i])%3 for w in (x,y) for i in range(59))
        if [d[i] for i in range(3)]!=[38,40,40]:return False
    return True

def result(raw):
    lines=raw.strip().splitlines()
    need(lines and all(line.startswith("pair ") for line in lines[:-1]),"malformed pair list")
    pairs=[tuple(map(int,s.split()[1:])) for s in lines[:-1]]
    header=lines[-1].split()
    need(header[0:2]==["complete","59"] and len(header)%2==0,"invalid summary")
    values=dict(zip(header[2::2],map(int,header[3::2])))
    need(set(values)=={"phases","expected","kernel","consistent","nonzero","balanced","exact"},"summary fields")
    need(values["phases"]==values["expected"]==2**29+1 and 2<=values["kernel"]<=8,"incomplete phase enumeration")
    need(0<=values["consistent"]<=values["phases"] and
         len(pairs)==len(set(pairs))==values["exact"]<=values["balanced"]<=values["nonzero"]<=values["kernel"]*values["consistent"],"impossible counts")
    need(all(len(pair)==4 and physical(pair) for pair in pairs),"invalid reported pair")
    return values

def legal_deficits(layout,mask):
    counts=[[0]*3 for k in range(2)]
    for i,j in enumerate(layout.support):
        c=layout.m[j];negative=(mask>>i)&1
        counts[0][(c+1+negative)%3]+=1;counts[1][(c+2-negative)%3]+=1
    for deficient in range(3):
        free=[20-int(j==deficient)-counts[0][j] for j in range(3)]
        if min(free)>=0 and sorted(free[j]+counts[1][j] for j in range(3))==[19,20,20]:
            yield deficient

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path);parser.add_argument("frontier",type=Path)
    parser.add_argument("output",type=Path);parser.add_argument("--orbits",nargs="+",type=int,default=list(range(8)))
    parser.add_argument("--shard",default="0/1");parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    shard,total=map(int,args.shard.split("/"))
    need(0<=shard<total and len(set(args.orbits))==len(args.orbits) and all(0<=i<8 for i in args.orbits),"invalid scope")
    args.output.mkdir(parents=True,exist_ok=True)
    field=L["Field"](59);front=json.loads(args.frontier.read_text())
    need([row["index"] for row in front]==list(range(8)),"use the full verified orientation frontier")
    pins={"source":digest(HERE/"asymmetric59-lift.cpp"),"layout":digest(HERE/"asymmetric59-lift.py"),
          "frontier":digest(args.frontier),"norm_receipt":digest(HERE/"asymmetric59-norm-receipt.json")}
    exe=digest(args.binary)
    for index in args.orbits:
        row=front[index];mask=L["MASKS"][index]
        need(row["planes"]==list(mask) and row["signs"]==sorted(set(row["signs"])),"invalid frontier row")
        layout=L["Layout"](field,mask)
        possible=Counter();stats=Counter();ordinal=0
        for negative in row["signs"]:
            for deficit in legal_deficits(layout,negative):
                belongs=ordinal%total==shard;ordinal+=1
                if not belongs:continue
                key=[index,negative,deficit];label="-".join(map(str,key))
                receipt=args.output/(label+".json")
                if receipt.exists():
                    job=json.loads(receipt.read_text());need(job["pins"]==pins and job["key"]==key,"stale task receipt")
                    values=result(job["stdout"]);need(job["result"]==values,"invalid resumed counts")
                else:
                    need(not args.check,"missing receipt "+label)
                    info=layout.prepare(negative,deficit)
                    need(not info["zero"],"unexpected zero norm source in this catalog")
                    with tempfile.TemporaryDirectory(dir=args.output) as tmp:
                        packet=Path(tmp)/"packet";L["save_packet"](info,packet,True)
                        raw=subprocess.check_output([str(args.binary.resolve()),str(packet),"--cyclic"],text=True)
                        values=result(raw)
                        job={"key":key,"pins":pins,"executable":exe,"packet":digest(packet),"result":values,"stdout":raw}
                        stage=Path(tmp)/"receipt";stage.write_text(json.dumps(job,sort_keys=True)+"\n");stage.replace(receipt)
                    if values["exact"]:print("PHYSICAL PAIR",label,raw,flush=True)
                possible["tasks"]+=1
                for name in ("phases","consistent","nonzero","balanced","exact"):stats[name]+=values[name]
                if possible["tasks"]%64==0:print(index,args.shard,possible["tasks"],dict(stats),flush=True)
        print("complete orbit",index,args.shard,"all legal tasks",ordinal,"finished",possible["tasks"],dict(stats),flush=True)
if __name__=="__main__":main()
