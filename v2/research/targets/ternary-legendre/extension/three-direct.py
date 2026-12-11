"""Independently generate balanced oriented changes and run exact three-position joins."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations,product
from pathlib import Path
import json
import re
import subprocess
import tempfile

ARROWS=((0,1),(2,1),(2,0),(1,0),(1,2),(0,2))
HERE=Path(__file__).resolve().parent


def need(b,why):
    if not b:raise ValueError(why)


def viable(p,arrows):
    h=(p+1)//3
    x,y=zip(*arrows)
    for deficient in range(3):
        common=[h-(k==deficient)-x.count(k) for k in range(3)]
        if min(common)>=0 and sorted(common[k]+y.count(k) for k in range(3))==[h-1,h,h]:return True
    return False


def canonical(p,positions,arrows):
    out=[]
    for i,j,k in permutations(range(3)):
        t=(positions[k]-positions[i])*pow((positions[j]-positions[i])%p,-1,p)%p
        for flip in (0,1):
            src,end=arrows[i][::(-1 if flip else 1)]
            rename={src:0,end:1,3-src-end:2}
            def encode(l):
                a,b=arrows[l][::(-1 if flip else 1)]
                return ARROWS.index((rename[a],rename[b]))
            out.append((t,encode(j),encode(k)))
    return min(out)


def keys(p):
    return sorted({canonical(p,(0,1,t),word) for t in range(2,p)
                   for z,f in product(ARROWS,repeat=2)
                   for word in [(ARROWS[0],z,f)] if viable(p,word)})


def seam_for(p,t):
    s=(0,1,t)
    width=min(max((d*(i-a))%p for i in s) for a in s for d in range(1,p))
    half=(p-1)//2
    seam=(half+1-width)//2+width-2
    if p==59:seam-=int(width>=4)+int(width>=6)+int(width>=7)
    return seam,width


def digest(p):return sha256(p.read_bytes()).hexdigest()


def summary(txt,p,key):
    lines=txt.splitlines();t,a,b=key
    need(bool(lines),"no completion record")
    m=re.fullmatch(r"complete (\d+) (\d+) (\d+) (\d+) left (\d+) right (\d+) queries (\d+) joined (\d+) hits (\d+)",lines[-1])
    need(m and tuple(map(int,m.groups()[:4]))==(p,t,a,b),"no matching complete coverage")
    vals=list(map(int,m.groups()[4:]))
    need(len(lines)==1+vals[-1] and all(l.startswith(f"pair {p} {t} {a} {b} ") for l in lines[:-1]),"bad witness count")
    for l in lines[:-1]:
        u,v=map(int,l.split()[-2:]);x=[0 if u>>i&1 else 1 if v>>i&1 else 2 for i in range(p)]
        need(not u&v and (u|v)<1<<p,"bad digit masks")
        y=x.copy()
        for j,e in zip((0,1,t),(0,a,b)):
            y[j]=ARROWS[e][1];need(x[j]==ARROWS[e][0],"bad directed change")
        h=(p+1)//3
        need(all(sorted(w.count(i) for i in range(3))==[h-1,h,h] for w in (x,y)),"witness composition")
        for s in range(1,p):
            d=[0,0,0]
            for w in (x,y):
                for i in range(p):d[(w[(i+s)%p]-w[i])%3]+=1
            need(d==[2*h-2,2*h,2*h],"witness fails literal shift")
    return dict(zip(("left","right","queries","joined","hits"),vals))


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--list",action="store_true")
    ap.add_argument("--binary",type=Path);ap.add_argument("--output",type=Path)
    ap.add_argument("--skip-keys",type=Path,help="JSON list of rows with p and key handled separately")
    ap.add_argument("--seconds",type=int,default=120,help="elapsed seconds for a single seam attempt")
    args=ap.parse_args()
    todo=[(p,k) for p in (53,59) for k in keys(p)]
    need([sum(p==q for p,k in todo) for q in (53,59)]==[86,96],"changed template coverage")
    if args.list: print(json.dumps([{"p":p,"key":k} for p,k in todo]));raise SystemExit
    need(args.binary and args.output and args.seconds>0,"missing executable, output or time")
    skips={(r["p"],tuple(r["key"])) for r in json.loads(args.skip_keys.read_text())} if args.skip_keys else set()
    need(skips<=set(todo),"unexpected skip")
    out=args.output;out.mkdir(exist_ok=True,parents=True)
    pins={"source_sha256":digest(HERE/"three-mixed.cpp"),"executable_sha256":digest(args.binary)}
    for p,key in [j for j in todo if j not in skips]:
        name="-".join(map(str,(p,*key)));f=out/(name+".json")
        if f.is_file():
            old=json.loads(f.read_text());need(old["pins"]==pins and old["counts"]==summary(old["stdout"],p,key),"stale cache")
            continue
        seam,width=seam_for(p,key[0]);attempt=[]
        for s in dict.fromkeys([seam,seam-1,seam-2,seam+1]):
            if not 0<=s<=(p-1)//2-1:continue
            try:
                r=subprocess.run([str(args.binary.resolve()),str(p),*map(str,key),str(s)],
                                 text=True,capture_output=True,timeout=args.seconds)
            except subprocess.TimeoutExpired:
                attempt.append([s,"timed out"]);continue
            if r.returncode:
                if "left-state cap exceeded" in r.stderr:attempt.append([s,"memory cap"]);continue
                raise RuntimeError((p,key,s,r.stderr))
            counts=summary(r.stdout,p,key)
            data={"p":p,"key":list(key),"seam":s,"width":width,"pins":pins,"counts":counts,"stdout":r.stdout}
            with tempfile.NamedTemporaryFile("w",dir=out,delete=False) as tmp:
                tmp.write(json.dumps(data,sort_keys=True)+"\n");tmpname=tmp.name
            Path(tmpname).replace(f);print("complete",name,s,counts,flush=True);break
        else:print("unresolved",name,attempt,flush=True)
