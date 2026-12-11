"""Independent checks for the three blocks determined by a common color."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent


def need(x,msg):
    if not x:
        raise ValueError(msg)


def rotate(e,j,p):
    j%=p
    return ((e<<j)|(e>>(p-j)))&((1<<p)-1)


def reverse(e,p):
    return sum(1<<(-j%p) for j in range(p) if e>>j&1)


def centers(e,p):
    r=reverse(e,p)
    return {j for j in range(p) if rotate(r,j,p)==e}


def product(a,b,p):
    v=0
    while b:
        low=b&-b
        v^=rotate(a,low.bit_length()-1,p)
        b-=low
    return v


def partition_controls():
    for p in (5,11):
        ring=(1<<p)-1
        n=proper=reflected=0
        rs=[reverse(i,p) for i in range(ring+1)]
        axes=[centers(i,p) for i in range(ring+1)]
        for e in range(1,ring):
            available=ring^e
            s=(available-1)&available
            while s:
                c=available^s
                n+=1
                if product(e,rs[s],p)==product(s,rs[e],p):
                    proper+=1
                    need(product(c,rs[s],p)==product(s,rs[c],p) and
                         product(c,rs[e],p)==product(e,rs[c],p),"third binary phase")
                    need(axes[s]==axes[c]==axes[e],"reflection axes disagree")
                    reflected+=bool(axes[e])
                s=(s-1)&available
        need(n==3**p-3*2**p+3 and proper>0 and reflected>0,"literal ordered partitions")
        print(p,"nonempty ordered partitions",n,"common phase",proper,"reflected",reflected)
    for p in (53,59):
        need(len({pow(2,j,p) for j in range(p-1)})==p-1,"binary irreducibility")
        u=p//2
        cases=0
        for a,b,c,d in combinations(range(p),4):
            for i,j,k,l in ((a,b,c,d),(a,c,b,d),(a,d,b,c)):
                if (i+j-k-l)%p==0:
                    need((i+j)%p in centers(sum(1<<x for x in (a,b,c,d)),p),
                         "equal signed sums without a common reflection")
                    cases+=1
        need(cases==p*u*(u-1)//2,"parallelogram count")
        print(p,"reflected four-position sets",cases)


def physical(p,e,b):
    return [0 if e>>j&1 else 1 if b>>j&1 else 2 for j in range(p)]


def profile(a,b):
    p=len(a)
    return [tuple(sum((w[(i+s)%p]-w[i])%3==d for w in (a,b) for i in range(p))
                  for d in range(3)) for s in range(1,p)]


def shape_set(p):
    # Sign reversal designates the two equal signs positive; the negative is sent
    # to zero and one positive to 1. Exchanging the positives inverts t.
    return [t for t in range(2,p) if t<=pow(t,-1,p) and
            not centers(1|2|1<<t,p)]


def dim(p,t):
    c=1|2|1<<t
    v={0}
    for j in range(1,(p+1)//2):
        m=(rotate(c,j,p)^rotate(c,-j,p))&c
        v|={a^m for a in v}
    return (p-1)//2-(len(v).bit_length()-1)


def parse(p,t,lines,plant=False):
    rows=[];end=None
    h=(p+1)//3
    s0=[(2*h-2,2*h,2*h)]*(p-1)
    if plant:
        e=780;w=2|1<<t;f=1<<5|1<<6;c=1|w;s=((1<<p)-1)^e^c
        s0=profile(physical(p,e,w|(s^f)),physical(p,e,w|f))
    for line in lines:
        words=line.split();vals=list(map(int,words[1:]))
        if words[0]=="pair":
            need(end is None and len(vals)==3,"bad witness record")
            e,x,y=vals
            need(all(0<=m<1<<p for m in vals) and not e&(x|y),"witness masks")
            xx,yy=physical(p,e,x),physical(p,e,y)
            need(all(sorted(z.count(d) for d in range(3))==[h-1,h,h] for z in (xx,yy)),
                 "unbalanced witness")
            need([j for j in range(p) if xx[j]==yy[j]!=0]==[0,1,t] and
                 xx[0]==2 and xx[1]==xx[t]==1 and profile(xx,yy)==s0,"incorrect witness")
            rows.append(vals)
        else:
            need(words[0]=="complete" and end is None and len(vals)==10,"bad summary")
            a,b,r,n,bal,skew,consistent,signs,weight,hits=vals
            need((a,b,r)==(p,t,dim(p,t)) and n==1<<r and
                 n>=bal>=skew>=consistent and signs>=consistent and signs>=weight>=hits==len(rows),
                 "dimension or counts")
            end=vals[2:]
    need(end is not None and len({tuple(r) for r in rows})==len(rows),"incomplete or duplicate witness")
    return {"t":t,"counts":end,"pairs":rows}


def literal(p,t,planted=False):
    h=(p+1)//3
    c={0,1,t}
    rest=set(range(p))-c;available=sorted(rest)
    plus={1,t};minus={0}
    conditions=[(2*h-2,2*h,2*h)]*(p-1)
    if planted:
        conditions=profile(physical(11,780,1170),physical(11,780,1122))
    ans=set();dyadic=0;integral=0
    for ee in combinations(available,h):
        e=set(ee);a=sum(1<<i for i in e);cc=sum(1<<i for i in c)
        if product(a,reverse(cc,p),p)==product(cc,reverse(a,p),p):dyadic+=1
        actual=[sum(((i+j)%p in e) for i in plus)-sum(((i+j)%p in e) for i in minus) for j in range(p)]
        if actual!=[actual[-i%p] for i in range(p)]:continue
        integral+=1
        s=rest-e
        for ff in combinations(sorted(s-{min(s)}),h-2):
            f=set(ff)
            b=sum(1<<i for i in plus|(s-f));y=sum(1<<i for i in plus|f)
            if profile(physical(p,a,b),physical(p,a,y))==conditions:ans.add((a,b,y))
    return dyadic,integral,ans


def generate(exe,p,t,plant=False):
    cmd=[str(exe.resolve()),str(p),str(t)]+(["--plant"] if plant else [])
    return parse(p,t,subprocess.run(cmd,text=True,check=True,capture_output=True).stdout.splitlines(),plant)


def controls(exe):
    partition_controls()
    for t in range(2,11):
        for plant in ([False,True] if t==10 else [False]):
            v=generate(exe,11,t,plant)
            dyad,integral,pairs=literal(11,t,plant)
            need(v["counts"][2:4]==[dyad,integral] and pairs=={tuple(r) for r in v["pairs"]},
                 "literal period-eleven search mismatch")
            if plant:need(pairs,"planted exact target lost")
    print("11 all nine signed positions and the planted nonconstant target replayed")


def census(exe,p,source):
    rec=[]
    for t in shape_set(p):
        row=generate(exe,p,t) if exe else parse(p,t,(source/f"{t}.out").read_text().splitlines())
        rec.append(row)
    return {"period":p,"columns":["dimension","dyadic_masks","of_required_size","integer_skew",
            "soluble","signed_lifts","balanced_lifts","exact"],"cases":rec,
            "totals":[sum(r["counts"][j] for r in rec) for j in range(1,8)]}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    a=ap.add_mutually_exclusive_group(required=True)
    a.add_argument("--controls",type=Path)
    a.add_argument("--binary",type=Path)
    a.add_argument("--directory",type=Path)
    ap.add_argument("--p",type=int,choices=(53,59))
    ap.add_argument("--write",type=Path)
    ap.add_argument("--compare",type=Path)
    args=ap.parse_args()
    if args.controls:
        controls(args.controls);return
    need(args.p in (53,59),"choose the period")
    data=census(args.binary,args.p,args.directory)
    if args.write:args.write.write_text(json.dumps(data,indent=2)+"\n")
    if args.compare:need(data==json.loads(args.compare.read_text()),"census mismatch")
    print(args.p,len(data["cases"]),"orientations, totals",data["totals"])

if __name__=="__main__":
    main()
