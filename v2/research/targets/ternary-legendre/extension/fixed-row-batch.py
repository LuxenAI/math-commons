"""Build, partition and independently check a shared search over centered mate masks."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from math import comb, isqrt
import os
from pathlib import Path
import runpy
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory

HERE = Path(__file__).resolve().parent
old = runpy.run_path(str(HERE/"fixed-row-mates.py"))
tern = old["core"]()
need = old["need"]
count_bits = old["count_bits"]
PRIMES = {11:(23,67),17:(103,137),53:(107,743),59:(709,827)}


def moments(s):
    p=len(s)
    x=tern["centered"](tern["digits"](s))
    need(tern["check_composition"](x) and p in PRIMES, "word size or composition")
    m=tern["moments"](x,3)
    d=tern["moments"]([i*i for i in x],4)
    u=m[1]
    e2=(u*u-d[2])%p
    y3=(-m[3]-3*u*(d[2]-e2)*pow(d[0],-1,p))%p
    c=(-m[2]*m[2]+4*u*(m[3]-y3)*pow(3,-1,p)-d[0]*d[4]-3*(d[2]**2+e2**2))%p
    return -e2%p,c,d[0]


def fold(s):
    p=len(s)
    squares={i*i%p for i in range(p)}
    variance,_,_=moments(s)
    v=0 if not variance else 1 if variance in squares else next(i for i in range(2,p) if i not in squares)
    u=next(t for t in range(1,p) if variance%p == v*t*t%p)
    z="".join(s[j*u%p] for j in range(p))
    need(moments(z)[0]==v, "dilation of the second mask moment")
    return v,z,u


def table(s,q,z):
    p=len(s)
    h=(p+1)//3
    x=tern["digits"](s)
    sq={i*i%q for i in range(q)}
    vp,c,mass=moments(s)
    ramified_squares={j*j%p for j in range(p)}
    yield [int((c+mass*e)%p in ramified_squares) for e in range(p)]
    for k in range(1,(p+1)//2):
        a=[sum(t*pow(z,sign*k*j%p,q) for j,t in enumerate(x))%q for sign in (1,-1)]
        d=[sum(t*t*pow(z,sign*k*j%p,q) for j,t in enumerate(x))%q for sign in (1,-1)]
        skew=d[0]*a[1]-a[0]*d[1]
        real=8*h-a[0]*a[1]-3*d[0]*d[1]
        yield [int((skew*skew+4*n*(real-3*n))%q in sq) for n in range(q)]


def data(rows):
    p=len(rows[0]);v=moments(rows[0])[0]
    need(0<len(rows)<=64 and len(set(rows))==len(rows) and
         all(len(s)==p and moments(s)[0]==v for s in rows),"inconsistent group")
    q=PRIMES[p][0]
    need(all(q%d for d in range(2,isqrt(q)+1)) and (q-1)%p==0,"first split prime")
    z=next(k for g in range(2,q) if (k:=pow(g,(q-1)//p,q))!=1)
    need(pow(z,p,q)==1,"primitive root")
    out=[f"fixed-row-v1 {p} {q} {z} {v} {len(rows)}"]
    for s in rows:
        out.append(s)
        out.extend(" ".join(map(str,t)) for t in table(s,q,z))
    return "\n".join(out)+"\n"


def groups(source):
    originals=json.loads(source.read_text())
    need(isinstance(originals,list) and originals and len(set(originals))==len(originals),
         "supply a JSON list of distinct physical first rows")
    out=defaultdict(dict)
    for s in originals:
        v,z,u=fold(s)
        out[len(s),v].setdefault(z,[]).append([s,u])
    ans={}
    for (p,v),entries in sorted(out.items()):
        ordered=sorted(entries)
        for start in range(0,len(ordered),64):
            label=f"{p}-{v}-{start//64}"
            selected=ordered[start:start+64]
            ans[label]={"p":p,"variance":v,"rows":selected,"originals":{z:entries[z] for z in selected}}
    return ans


@lru_cache(None)
def half_counts(p):
    """Count subsets by cardinality and first two moments, without any Fourier arithmetic."""
    k=(p+1)//3-1
    ways=[Counter() for _ in range(k+1)];ways[0][0,0]=1
    for j in range(1,(p+1)//2):
        for n in range(min(k,j),0,-1):
            for (s,v),a in ways[n-1].items():
                ways[n][(s+j)%p,(v+j*j)%p]+=a
    return ways


def measure(p,v,split,slice_,slices):
    center=split%2; a=split//2; b=(p+1)//3-1-center-a
    ways=half_counts(p)
    left=sum(n for (s,u),n in ways[a].items() if s%slices==slice_)
    right=sum(n for (s,u),n in ways[b].items() if s%slices==slice_)
    pairs=sum(n*ways[b][s,(v-u)%p] for (s,u),n in ways[a].items() if s%slices==slice_)
    if a==b:
        diagonal=sum(n for (s,u),n in ways[a].items() if s%slices==slice_ and 2*u%p==v)
        need((pairs+diagonal)%2==0,"reflection count")
        pairs=(pairs+diagonal)//2
    return [left,right,pairs]


def reflect(n,p):
    return sum(1<<(-j%p) for j in range(p) if n>>j&1)


def audit_files(group,paths,slices,complete=True,literal=False):
    p=group["p"];v=group["variance"];q,q2=PRIMES[p];rows=group["rows"]
    half=p//2;k=(p+1)//3-1
    seen=set();masks=[set() for _ in rows]
    positive=((1<<(half+1))-2)
    for path in paths:
        lines=path.read_text().splitlines()
        need(lines and lines[0].split()==["packet",str(p),str(q),str(v),*rows],"raw packet identity")
        pending=[[] for _ in rows];pending_key=None
        for line in lines[1:]:
            f=line.split()
            if f[0]=="mask":
                sp,sl,r,n=map(int,f[1:])
                need(0<=r<len(rows) and count_bits(n)==k and 0<=n<1<<p and n not in masks[r],"mask identity")
                need((n&1)==sp%2 and count_bits(n&positive)==sp//2, "right half weight")
                sites=[j for j in range(p) if n>>j&1]
                a=[j for j in sites if 0<j<=half]
                b=[p-j for j in sites if j>half]
                need(sum(sites)%p==0 and sum(a)%p%slices==sl and sum(j*j for j in sites)%p==v,
                     "mask moments or slice")
                need(len(a)<len(b) or n&positive<=reflect(n,p)&positive,"reflection convention")
                need(tern["admissible_moments"](tern["digits"](rows[r]),sites) is not None,"fourth moment")
                masks[r].add(n);pending[r].append(n)
                need(pending_key in (None,(sp,sl)),"mask moved to a different cut");pending_key=sp,sl
            else:
                need(f[0]=="cut" and len(f)==7+2*len(rows),"cut syntax")
                sp,sl,sc,stored,queried,pairs,*c=map(int,f[1:])
                need(0<=sp<=k and 0<=sl<sc==slices and (sp,sl) not in seen,"cut identity")
                need(pending_key in (None,(sp,sl)),"wrong mask cutoff")
                need([stored,queried,pairs]==measure(p,v,sp,sl,slices),"independent half-subset counts")
                for j,out in enumerate(pending):
                    h=0
                    for n in out:h^=n
                    need(c[2*j:2*j+2]==[len(out),h],"cut mask digest")
                seen.add((sp,sl));pending=[[] for _ in rows];pending_key=None
        need(pending_key is None,"unfinished cut")
    if complete:need(len(seen)==(k+1)*slices,"missing cut")
    result=[]
    for s,ms in zip(rows,masks):
        need(old["split_squares"](s,ms,q)==ms,"first prime replay")
        tail=old["split_squares"](s,ms,q2)
        hits=set()
        for n in tail:
            for mask in (n,reflect(n,p)):
                z=[j for j in range(p) if mask>>j&1]
                for y in tern["orientations"](tern["digits"](s),z):
                    if tern["profiles"](tern["digits"](s),y)[1]:
                        hits.add((mask,tern["raw"](y)))
        if literal:
            need(complete and p<20 and sorted(hits)==old["literal_small"](s),"literal controls")
        result.append({"row":s,"first_prime_masks":len(ms),"second_prime_masks":len(tail),
                       "first_mask_sha256":sha256("\n".join(map(str,sorted(ms))).encode()).hexdigest(),
                       "mates":sorted(hits)})
    return {"p":p,"variance":v,"cuts":len(seen),"rows":result}


def run(binary,packet,lo,hi,slice_,slices,path):
    with NamedTemporaryFile(dir=path.parent,prefix=path.name+".",suffix=".pending",delete=False) as g:
        part=Path(g.name)
        try:
            with packet.open("rb") as f:
                subprocess.run([binary.resolve(),str(lo),str(hi),str(slice_),str(slices)],stdin=f,stdout=g,check=True)
            g.flush();os.fsync(g.fileno())
        except BaseException:
            part.unlink(missing_ok=True)
            raise
    os.replace(part,path)


def controls(binary):
    with TemporaryDirectory() as temp:
        dest=Path(temp)
        for p,pair in ((11,("00202111221","02201121012")),(17,("01012212002122101","00210221111220120"))):
            for s in pair:
                v,trans,u=fold(s)
                # A translated first row has the same spectra and exercises two bit lanes.
                second=trans[1:]+trans[:1]
                rows=[trans,second]
                packet=dest/"input";packet.write_text(data(rows))
                paths=[dest/"lane0",dest/"lane1"]
                for sl,path in enumerate(paths):
                    run(binary,packet,0,(p+1)//3-1,sl,2,path)
                result=audit_files({"p":p,"variance":v,"rows":rows},paths,2,literal=True)
                print(p,s,"two lanes",[(r["first_prime_masks"],len(r["mates"])) for r in result["rows"]])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="mode",required=True)
    c=sub.add_parser("controls");c.add_argument("binary",type=Path)
    c=sub.add_parser("prepare");c.add_argument("rows",type=Path);c.add_argument("dest",type=Path)
    for m in ("run","audit"):
        c=sub.add_parser(m);c.add_argument("dest",type=Path);c.add_argument("group")
        c.add_argument("--slices",type=int,default=2)
        if m=="run":
            c.add_argument("binary",type=Path);c.add_argument("--slice",type=int,required=True)
            c.add_argument("--cut",type=int,required=True)
        else:
            c.add_argument("--partial",action="store_true");c.add_argument("--write",type=Path)
    a=ap.parse_args()
    if a.mode=="controls":
        controls(a.binary);return
    if a.mode=="prepare":
        a.dest.mkdir(exist_ok=True,parents=True)
        catalog=groups(a.rows)
        for name,g in catalog.items():
            packet=data(g["rows"])
            g["source_sha256"]=sha256((HERE/"fixed-row-batch.cpp").read_bytes()).hexdigest()
            g["packet_sha256"]=sha256(packet.encode()).hexdigest()
            path=a.dest/(name+".packet")
            if path.exists():need(path.read_text()==packet,"existing packet differs")
            else:path.write_text(packet)
        target=a.dest/"manifest.json"
        out=json.dumps(catalog,indent=2)+"\n"
        if target.exists():need(target.read_text()==out,"existing campaign differs")
        else:target.write_text(out)
        print({name:len(g["rows"]) for name,g in catalog.items()});return
    catalog=json.loads((a.dest/"manifest.json").read_text());g=catalog[a.group]
    packet=a.dest/(a.group+".packet")
    need(g["source_sha256"]==sha256((HERE/"fixed-row-batch.cpp").read_bytes()).hexdigest(),"campaign source changed")
    need(data(g["rows"]).encode()==packet.read_bytes() and
         sha256(packet.read_bytes()).hexdigest()==g["packet_sha256"],"altered or inconsistent packet")
    out=a.dest/a.group;out.mkdir(exist_ok=True)
    if a.mode=="run":
        need(0<=a.slice<a.slices<=g["p"] and 0<=a.cut<=(g["p"]+1)//3-1,"cut arguments")
        path=out/f"{a.cut}-{a.slice}-of-{a.slices}.out"
        if not path.exists():run(a.binary,packet,a.cut,a.cut,a.slice,a.slices,path)
    else:
        result=audit_files(g,sorted(out.glob(f"*-of-{a.slices}.out")),a.slices,not a.partial)
        if a.write:a.write.write_text(json.dumps(result,indent=2)+"\n")
        print(result["p"],a.group,"cuts",result["cuts"],"first and second masks",
              sum(x["first_prime_masks"] for x in result["rows"]),sum(x["second_prime_masks"] for x in result["rows"]),
              "mates",sum(len(x["mates"]) for x in result["rows"]))


if __name__=="__main__":
    main()
