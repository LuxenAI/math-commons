"""Direct controls and receipt verifier for the additive modulo-four correlation equations."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
short=runpy.run_path(str(HERE/"four-progressions.py"))
require=short["require"]
ROOTS=((1,0),(0,1),(-1,-1))


def times(a,b):
    x,y=a
    z,w=b
    return x*z-y*w,x*w+y*z-y*w


def direct(p,shape,phase,pins=()):
    """Compute the ordinary integer lag error before multiplication by (X+Y) delta*."""
    sites=short["positions"](shape)
    x=[None]*p
    y=x.copy()
    for i,k in zip(sites,map(int,phase)):
        x[i],y[i]=short["ARROWS"][k]
    for i,d in pins:
        require(x[i] is None and 0<=d<3,"invalid control pin")
        x[i]=y[i]=d
    free=[i for i in range(p) if x[i] is None]
    matched=balanced=0
    true=set()
    h=(p+1)//3
    for digits in product(range(3),repeat=len(free)):
        for i,d in zip(free,digits):
            x[i]=y[i]=d
        error=[]
        for lag in range(p):
            c=[0,0,0]
            for word in (x,y):
                for i,v in enumerate(word):
                    c[(v-word[(i-lag)%p])%3]+=1
            error.append((c[0]-c[2]-(2*p if lag==0 else -2),c[1]-c[2]))
        # Compute the error times delta* before convolving by the much denser X+Y.
        first=[]
        for j in range(p):
            a=b=0
            for i in sites:
                ux,uy=ROOTS[x[i]]
                vx,vy=ROOTS[y[i]]
                dx,dy=ux-vx,uy-vy
                g,k=times(error[(j+i)%p],(dx-dy,-dy))
                a+=g
                b+=k
            first.append((a,b))
        for j in range(p):
            a=b=0
            for i in range(p):
                ux,uy=ROOTS[x[i]]
                vx,vy=ROOTS[y[i]]
                g,k=times(first[(j-i)%p],(ux+vx,uy+vy))
                a+=g
                b+=k
            if (a|b)&3:
                break
        else:
            matched+=1
            if all(sorted(word.count(d) for d in range(3))==[h-1,h,h] for word in (x,y)):
                balanced+=1
                if not any(a or b for a,b in error):
                    true.add(tuple(sum(1<<i for i,x_i in enumerate(x) if x_i==d) for d in (0,1)))
    return matched,balanced,true


def run(binary,p,s,k,mask,pins=(),timeout=None):
    cmd=[str(binary),str(p),s,k,str(mask),*(f"{i}={d}" for i,d in pins)]
    rows=subprocess.check_output(cmd,text=True,timeout=timeout,stderr=subprocess.PIPE).splitlines()
    last=rows[-1].split()
    require(last[:5]==["complete",str(p),s,k,str(mask)] and len(last)==13,"incomplete solver report")
    stats=list(map(int,last[4:]))
    hits=set()
    for row in rows[:-1]:
        t=row.split()
        require(t[:4]==["pair",str(p),s,k] and len(t)==6,"unexpected solver output")
        z,o=map(int,t[-2:])
        require((z,o) not in hits,"duplicate pair")
        hits.add((z,o))
    require(len(hits)==stats[-1],"wrong number of words")
    return stats,hits


def controls(binary):
    cases=[(5,"0123",short["packed_key"](k)) for k in short["templates"](5,"0123")]
    cases.extend((11,s,k) for s,k in (("0123","0143"),("0125","0134"),("0125","0204"),
                                          ("0123","0033"),("0134","0032")))
    positive=set()
    totals=[0,0,0]
    for p,s,k in cases:
        result=direct(p,s,k)
        free=set(range(p))-set(short["positions"](s))
        opts=[sum(1<<i for i in free if i%2==0),sum(1<<i for i in free if i%3!=0)]
        if p==5:
            opts.extend([0,sum(1<<i for i in free)])
        for mask in set(opts):
            stats,words=run(binary,p,s,k,mask)
            require((stats[-3],stats[-2],words)==result,"disagreement with direct cyclic lag error")
        if result[-1]:
            positive.add((p,s))
        totals=[a+b for a,b in zip(totals,(result[0],result[1],len(result[2])))]
    require({(5,"0123"),(11,"0123"),(11,"0125")}<=positive,"missing positive support classes")
    for d in range(3):
        pins=[(4,d)]
        stats,words=run(binary,5,"0123","0143",0,pins)
        require((stats[-3],stats[-2],words)==direct(5,"0123","0143",pins),"pin control mismatch")
    pins=((2,1),(4,1),(6,1),(7,0),(8,1),(9,1))
    sites=short["positions"]("0135")
    mask=sum(1<<i for i in range(17) if i not in sites and all(i!=j for j,d in pins) and i%2==0)
    stats,words=run(binary,17,"0135","0302",mask,pins)
    require((stats[-3],stats[-2],words)==direct(17,"0135","0302",pins)==(1,0,set()),"unbalanced modular control")
    print("length 17: one modular match rejected by composition")
    print(len(cases),"direct controls;",*totals,"unrestricted mod4 matches, balanced matches, true pairs")


def verify_tree(p,s,k,node,pins,binary):
    if "pin" in node:
        i=node["pin"]
        require(type(i) is int and 0<=i<p and i not in short["positions"](s)
                and all(i!=j for j,d in pins) and len(node["children"])==3,"invalid split")
        counts=[verify_tree(p,s,k,ch,(*pins,(i,d)),binary) for d,ch in enumerate(node["children"])]
        return tuple(map(sum,zip(*counts)))
    a=node["counts"]
    require(len(a)==9 and all(type(x) is int and x>=0 for x in a),"invalid counters")
    mask,rank,nl,nr,ll,lr,joins,bal,hits=a
    fixed=sum(1<<i for i in short["positions"](s))+sum(1<<i for i,d in pins)
    require(mask<1<<p and mask&fixed==0 and rank<=4*(p-4-len(pins)) and ll<=nl and lr<=nr
            and joins<=ll*lr and hits<=bal<=joins and hits==0,"invalid exclusion")
    if binary:
        actual,words=run(binary,p,s,k,mask,pins)
        require(actual==a and not words,"replay mismatch")
    return joins,bal,hits


def verify(binary,pick,shape):
    records=json.loads((HERE/"four-frontier-mod4.json").read_text())
    require(records["schema"]==1,"unknown receipt version")
    seen=set()
    counts={}
    for row in records["rows"]:
        p,s,k=row["p"],row["shape"],row["phase"]
        if (pick and p!=pick) or (shape and shape!=s):
            continue
        require(p in (53,59) and s in short["all_shapes"](p) and tuple(map(int,k)) in short["templates"](p,s)
                and (p,s,k) not in seen,"unknown or repeated template")
        seen.add((p,s,k))
        joins,bal,hits=verify_tree(p,s,k,row["tree"],(),binary)
        old=counts.get(p,[0,0,0])
        counts[p]=[old[0]+1,old[1]+joins,old[2]+bal]
    require(seen,"empty receipt selection")
    for p,entry in sorted(counts.items()):
        print(p,*entry,"templates, mod4 joins, balanced joins; zero exact pairs")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--controls",type=Path,metavar="EXECUTABLE")
    parser.add_argument("--replay",type=Path,metavar="EXECUTABLE")
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--shape")
    args=parser.parse_args()
    if args.controls:controls(args.controls.resolve())
    if args.check or args.replay:verify(args.replay.resolve() if args.replay else None,args.p,args.shape)
    if not (args.controls or args.replay or args.check):parser.error("choose a check")
