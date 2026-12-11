"""Independent small controls and receipt replay for the common-symbol four-change search."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
short=runpy.run_path(str(HERE/"four-progressions.py"))
need=short["require"]


def keys(p,shape):
    return [short["packed_key"](k) for k in short["templates"](p,shape) if all(e%3==0 for e in k)]


def run(binary,p,shape,which):
    sites=short["positions"](shape)
    result=subprocess.run([str(binary),str(p),*map(str,sites),*which],capture_output=True,text=True,check=True)
    spaces=[];cases=[];pairs=set()
    for line in result.stdout.splitlines():
        f=line.split()
        if len(f)==5 and f[0]=='space':spaces.append(list(map(int,f[1:])))
        elif len(f)==5 and f[0]=='complete':cases.append([f[1],*map(int,f[2:])])
        elif len(f)==5 and f[0]=='pair':pairs.add((f[1],*map(int,f[2:])))
        else:raise ValueError("bad shared output "+line)
    need(len(spaces)==2 and [a[0] for a in spaces]==[(p+1)//3-1,(p+1)//3],"weight coverage")
    need([a[0] for a in cases]==which and len(pairs)==sum(x[-1] for x in cases),"orientation coverage")
    return spaces,cases,pairs


def corr(a,b,j):
    return sum(x*b[(i-j)%len(a)] for i,x in enumerate(a))


def check_exception(p,shape,key,e_mask):
    """Recover every mod-four lift for one E by indexed equations and dense elimination."""
    h=(p+1)//3
    sites=short["positions"](shape)
    delta=[0]*p
    for i,phase in zip(sites,key):
        delta[i]=1 if phase=="0" else -1
    s=list(map(abs,delta))
    e=[(e_mask>>i)&1 for i in range(p)]
    n=sum(e)
    c=[1-x-y for x,y in zip(e,s)]
    loc=[i for i,v in enumerate(c) if v]
    need(n in (h-1,h) and e_mask<1<<p and min(c)>=0,"invalid fixed E")
    rows=[]
    for j in range(1,p):
        a=corr(e,s,j)-corr(s,e,j)
        b=3*corr(e,e,j)+corr(c,c,j)+corr(delta,delta,j)-(2*n-h-1)
        need(a%2==b%2==0,"inconsistent parity")
        rows.append([((e[(i+j)%p]-e[(i-j)%p])%2) for i in loc]+[(a//2)%2])
        rows.append([((c[(i+j)%p]+c[(i-j)%p])%2) for i in loc]+[(b//2)%2])
    if n==h-1:
        rows.append([1]*len(loc)+[(h-2)%2])
    pivots=[]
    for col in range(len(loc)):
        rank=len(pivots)
        q=next((i for i in range(rank,len(rows)) if rows[i][col]),None)
        if q is None:
            continue
        rows[rank],rows[q]=rows[q],rows[rank]
        for i in range(len(rows)):
            if i!=rank and rows[i][col]:
                rows[i]=[a^b for a,b in zip(rows[i],rows[rank])]
        pivots.append(col)
    need(all(not any(r) for r in rows[len(pivots):]),"inconsistent lift")
    free=sorted(set(range(len(loc)))-set(pivots))
    counts=Counter()
    correct=hits=0
    for values in product((0,1),repeat=len(free)):
        f=[0]*len(loc)
        for i,x in zip(free,values):
            f[i]=x
        for i,row in zip(pivots,rows):
            f[i]=(row[-1]+sum(v*row[j] for j,v in zip(free,values)))%2
        weight=sum(f)
        counts[weight]+=1
        if weight!=h-2 and (n!=h or weight!=h-3):
            continue
        correct+=1
        x=[0]*p
        for i,v in zip(loc,f):
            x[i]=1+v
        y=x.copy()
        for i in sites:
            x[i],y[i]=(1,2) if delta[i]==1 else (2,1)
        def target(j):
            counts=Counter((w[i]-w[(i-j)%p])%3 for w in (x,y) for i in range(p))
            return tuple(counts[i] for i in range(3))==(2*h-2,2*h,2*h)
        hits+=all(target(j) for j in range(1,p))
    return len(pivots),dict(sorted(counts.items())),correct,hits


def direct(p,shape,which):
    h=(p+1)//3;s=short["positions"](shape)
    S=[int(i in s) for i in range(p)]
    outside=[i for i in range(p) if i not in s]
    stats={key:[0,0] for key in which};supports={}
    for n in (h-1,h):
        supports[n]=0
        for E in combinations(outside,n):
            e=[int(i in E) for i in range(p)]
            if any((corr(e,S,j)-corr(S,e,j))%2 for j in range(p)):continue
            supports[n]+=1
            C=[i for i in outside if i not in E]
            for key in which:
                delta=[0]*p
                for i,phase in zip(s,key):delta[i]=1 if phase=='0' else -1
                count=0
                for F in product((0,1),repeat=len(C)):
                    if n==h-1 and (sum(F)-(h-2))%2:continue
                    w=[0]*p
                    for i,v in zip(C,F):w[i]=1-2*v
                    for j in range(1,p):
                        if (corr(w,e,j)-corr(e,w,j))%4:break
                        if (3*corr(e,e,j)+corr(w,w,j)+corr(delta,delta,j)-(2*n-h-1))%4:break
                    else:count+=1
                stats[key][0]+=int(count>0);stats[key][1]+=count
    ring=(1<<p)-1;mask=sum(1<<i for i in s);pairs=set()
    for key in which:
        _,base=short["brute"](p,shape,tuple(map(int,key)))
        for x0,x1 in base:
            y0=(x0&~mask)|sum(1<<i for i,k in zip(s,key) if k=='3')
            pairs.add((key,ring^x0^x1,x0,y0))
    return supports,stats,pairs


def controls(binary):
    total=0;hits=0
    for p in (5,11):
        for shape in short['all_shapes'](p):
            which=keys(p,shape)
            spaces,rows,pairs=run(binary,p,shape,which)
            support,stats,truth=direct(p,shape,which)
            need(pairs==truth,"small witness mismatch")
            need(all(support[n]==accepted for n,rank,masks,accepted in spaces),"small support mismatch")
            need(all([cons,sol]==stats[key] for key,cons,sol,num in rows),"small modular system mismatch")
            total+=len(which);hits+=len(pairs)
    need(hits>0,"missing positive control")
    print("independent shared controls",total,"orientations,",hits,"genuine pairs")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--controls',metavar="EXECUTABLE",type=Path)
    parser.add_argument('--replay',metavar="EXECUTABLE",type=Path)
    parser.add_argument('--p',type=int,choices=(53,59));parser.add_argument('--shape')
    parser.add_argument('--exceptions',action='store_true')
    args=parser.parse_args()
    if args.controls:controls(args.controls.resolve())
    if args.exceptions:
        cases=[
            (53,"0.3.4.11","0330",4559891619660256,25,40,{10:8,12:12,14:24,16:40,18:24,20:12,22:8}),
            (59,"0.4.7.12","0330",253073827136823304,28,70,{10:3,12:5,14:26,16:59,18:70,20:59,22:26,24:5,26:3}),
            (59,"0.6.7.16","0303",28720792114729476,27,76,{12:9,13:17,14:9,15:17,16:38,17:38,18:38,19:38,20:17,21:9,22:17,23:9}),
            (59,"0125","0303",91838514344375040,27,70,{9:1,11:5,12:3,13:13,14:15,15:25,16:31,17:35,18:35,19:31,20:25,21:15,22:13,23:3,24:5,26:1})
        ]
        for p,shape,key,e,rank,balanced,weights in cases:
            got=check_exception(p,shape,key,e)
            need(got==(rank,weights,balanced,0),"fixed E mismatch")
            print(p,shape,got)
    if args.replay:
        data=json.loads((HERE/"four-frontier-shared.json").read_text())
        if args.p:need(str(args.p) in data,"no complete receipt for selected length")
        matched=0
        for p in ([args.p] if args.p else sorted(map(int,data))):
            rows=data[str(p)]
            need({r["shape"] for r in rows}==set(short['all_shapes'](p)) and len(rows)==len(short['all_shapes'](p)),"incomplete support orbit coverage")
            for r in rows:
                shape=r["shape"]
                if args.shape and args.shape!=shape:continue
                matched+=1
                result=run(args.replay.resolve(),p,shape,keys(p,shape))
                need(result==(r["space"],r["cases"],set()),"shared receipt mismatch")
                print("verified",p,shape,flush=True)
        need(matched>0,"no such completed shape")
