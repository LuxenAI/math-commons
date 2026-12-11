"""Verify the cosine enclosures and receipts, or independently enumerate a small period."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent


def need(ok,why):
    if not ok:raise ArithmeticError(why)


def grids(certify):
    source=(HERE/"one-split-pair-mixed.cpp").read_text()
    matches=re.findall(r"if constexpr\(p==(\d+)\)\{int tab\[\]=\{([^}]+)\}",source)
    result={int(p):tuple(map(int,data.split(","))) for p,data in matches}
    need(set(result)=={11,17,53,59},"grid coverage")
    if certify:
        from flint import arb,ctx
        ctx.prec=128
        for p,vals in result.items():
            need(len(vals)==p,"grid length")
            for j,z in enumerate(vals):
                need(abs(4096*(2*arb.pi()*j/p).cos()-z)<arb(1)/2,"certified cosine")
    return result


def profile(x):
    p=len(x)
    out=[]
    for s in range(1,p//2+1):
        c=Counter((x[(i+s)%p]-x[i])%3 for i in range(p))
        out.append((c[0],(c[1]-c[2])//3))
    return out


def spectral(p,k,j,A,B,C,tab):
    m=p//2;h=(p+1)//3
    for r in range(1,m+1):
        a,b,c=(sum(tab[(r*i)%p] for i in mask) for mask in (A,B,C))
        v=max(0,abs(2*b+c)-(3*h+1)//2);z=max(0,abs(c)-h//2)
        if 3*(v*v+3*z*z)>8*(p+1)*4096**2:return False
        aa=max(0,abs(a)-h//2);bb=max(0,abs(b)-h//2)
        if 9*(aa*aa+bb*bb)>8*(p+1)*4096**2:return False
    return True


def small(p,k,tab,planted):
    h=(p+1)//3;n=(h-2)//2;m=p//2;j=(1-2*k)%p
    sites=set(range(1,m+1))-{min(k,p-k),min(j,p-j)}
    def sym(block):return set(block)|{(-v)%p for v in block}
    anchors=[]
    for a in combinations(range(2,m+1),h//2):
        A=sym(a)
        wind=tuple(int((t-1)%p in A)-int((t+1)%p in A) for t in range(1,m+1))
        anchors.append((A,wind))
    total=[0]*6
    for b in combinations(sorted(sites),n):
        for c in combinations(sorted(sites-set(b)),n):
            B=sym(b)|{j};C=sym(c)|{0,k}
            y=[0 if i in B else 1 if i in C else 2 for i in range(p)]
            P=profile(y)
            for A,w in anchors:
                if any(s+t for s,(_e,t) in zip(w,P)):continue
                total[0]+=1
                if not spectral(p,k,j,A,B,C,tab):continue
                total[1]+=1
                free=[d for d in range(2,m+1) if d not in A]
                for center in (0,1):
                    soluble=0
                    goals=[2*h-2]*(p//2)
                    if planted:
                        sel=sym(free[:((h if center else h-1)-center-1)//2])|{1}|({0} if center else set())
                        xp=profile([0 if i in A else 1 if i in sel else 2 for i in range(p)])
                        goals=[a+b for (a,_),(b,_) in zip(xp,P)]
                    for bmask in range(1<<len(free)):
                        X1={1}|({0} if center else set())
                        X1|=sym([g for i,g in enumerate(free) if bmask>>i&1])
                        x=[0 if i in A else 1 if i in X1 else 2 for i in range(p)]
                        xp=profile(x)
                        if any((a+b-g)%4 for (a,_),(b,_),g in zip(xp,P,goals)):continue
                        soluble=1;total[3]+=1
                        if sorted(Counter(x).values())!=[h-1,h,h]:continue
                        total[4]+=1
                        if all(a+b==g and u+v==0 for (a,u),(b,v),g in zip(xp,P,goals)):
                            total[5]+=1
                    total[2]+=soluble
    return total


def receipt(path,p,independent,planted):
    m=p//2;h=(p+1)//3;n=(h-2)//2
    expected={k for k in range(1,p) if (1-2*k)%p not in (0,k,p-k)}
    sizes=[]
    for s in ((m-2)//2,m-2-(m-2)//2):
        sizes.append(sum(comb(s,a)*comb(s-a,b) for a in range(n+1) for b in range(n+1)
                         if 0<=s-a-b<=n))
    tab=grids(False)[p]
    data={}
    for line in Path(path).read_text().splitlines():
        row=list(map(int,line.split()))
        need(len(row)==11 and row[0]==p and row[1] in expected and row[1] not in data,"stride")
        k=row[1];need(row[2:4]==sizes and row[4]>=row[5]>=row[6],"stage coverage")
        if independent:
            need(p in (11,17) and row[5:]==small(p,k,tab,planted),"literal independent centered completions")
        data[k]=row
    need(set(data)==expected,"missing geometry")
    out=[sum(v[i] for v in data.values()) for i in range(4,11)]
    if planted:need(p in (11,17) and out[-1]>=2*out[2] and out[-1]>0,"planted positive target")
    if p==53:need(out==[9174951343,69631296,64,0,0,0,0],"complete 53 counts")
    print(p,"geometries",len(expected),"checked, anchors, spectral, soluble centers, binary, balanced, exact",out)


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--grid",action="store_true")
    ap.add_argument("--period",type=int,choices=(11,17,53,59))
    ap.add_argument("--receipt")
    ap.add_argument("--literal",action="store_true")
    ap.add_argument("--planted",action="store_true")
    args=ap.parse_args()
    if args.grid:grids(True);print("certified grids at 11, 17, 53, 59")
    if args.receipt:receipt(args.receipt,args.period,args.literal,args.planted)
