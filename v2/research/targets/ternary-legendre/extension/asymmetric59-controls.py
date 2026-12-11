"""Compare the period-11 lift with literal ternary fillings and integer autocorrelations."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
L=runpy.run_path(str(HERE/"asymmetric59-lift.py"))
require=L["require"]

def shifted_moment(p,counts,k,modulus):
    # Evaluate integer Eisenstein coefficients directly at a primitive root.
    # theta+2 is an order-three root modulo four at these two periods.
    squares={j*j%p for j in range(1,p)}
    a=[0]*p
    for i,(u,v) in enumerate(counts):
        index=k*i%p
        a[index]+=u+2*v
        for s in squares:a[(index+s)%p]+=v
    return [(x-a[-1])%modulus for x in a[:-1]]

def literal(layout,signs,deficit):
    f=layout.f;p=f.p;h=(p+1)//3
    x=[-1]*p;y=x.copy()
    for i,j in enumerate(layout.support):
        n=(signs>>i)&1;m=layout.m[j]
        x[j]=(m+1+n)%3;y[j]=(m+2-n)%3
    common=[h-int(i==deficit)-x.count(i) for i in range(3)]
    target=0
    for j,n in enumerate(common):
        if n%2:target^=j+1
    counts={"nonzero":0,"balanced":0,"exact":0}
    cases=set()
    for word in product(range(3),repeat=len(layout.outside)):
        parity=0
        for j,d in zip(layout.outside,word):x[j]=d;y[j]=d;parity^=d+1
        if parity!=target:continue
        residual=[(0,0)]
        for lag in range(1,p):
            diffs=[0,0,0]
            for row in (x,y):
                for j in range(p):diffs[(row[(j+lag)%p]-row[j])%3]+=1
            residual.append((diffs[0]-diffs[2]+2,diffs[1]-diffs[2]))
        if any(shifted_moment(p,residual,2,2)) or any(shifted_moment(p,residual,1,4)):continue
        counts["nonzero"]+=1
        if [word.count(i) for i in range(3)]!=common:continue
        counts["balanced"]+=1
        if any(e!=(0,0) for e in residual):continue
        counts["exact"]+=1
        cases.add((*L["planes"](x),*L["planes"](y)))
    return counts,cases

def check(binary,directory,layout,n,deficit,positive=()):
    data=layout.prepare(n,deficit);path=directory/"small.packet"
    L["save_packet"](data,path,True)
    expected,pairs=literal(layout,n,deficit)
    results=[]
    for mode in ([],["--cyclic"]):
        text=subprocess.check_output([binary,str(path)]+mode,text=True).splitlines()
        actual={tuple(map(int,s.split()[1:])) for s in text if s.startswith("pair ")}
        tail=text[-1].split()
        require(tail[:2]==["complete","11"],"small-mode output")
        metrics=dict(zip(tail[2::2],map(int,tail[3::2])))
        require(metrics["phases"]==(1 if data["zero"] else 33) and
                actual==pairs and metrics["exact"]==len(actual) and
                all(metrics[k]==v for k,v in expected.items()),"direct integer control failed")
        results.append(metrics)
    require(results[0]==results[1] and set(positive)<=pairs,"missing positive or differing phase coverage")
    return expected

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("binary",type=Path)
    ap.add_argument("--pilot",action="store_true",help="also replay the complete period-59 pilot with the cyclic enumerator")
    args=ap.parse_args();binary=str(args.binary.resolve());f=L["Field"](11)
    field59=L["Field"](59)
    for i,mask in enumerate(L["MASKS"]):
        layout=L["Layout"](field59,mask)
        columns=[field59.evaluate(L["planes"]([c if k==j else -1 for k in range(59)]),1)
                 for j,c in enumerate(layout.m) if c>=0]
        span=L["LinearMap"](columns)
        require(span.reduce(layout.half)[1]!=0,"a zero norm source is possible")
        require(len(layout.system.pivots)==[86,85,86,84,83,85,84,84][i],"unexpected layout rank")
    print("period-59 rank and nonzero norm-source checks",len(L["MASKS"]))
    with TemporaryDirectory() as temp:
        directory=Path(temp)
        planted=0;cases=0;solns=0
        for xx,yy in (("00011021212","20122101002"),("00122201011","10212002021")):
            x=list(map(int,xx));y=list(map(int,yy))
            a=L["planes"](x);b=L["planes"](y)
            layout=L["Layout"](f,(a[0]^b[0],a[1]^b[1]))
            n=sum(1<<i for i,j in enumerate(layout.support) if x[j]==(layout.m[j]+2)%3)
            d=next(i for i in range(3) if x.count(i)==3)
            solns+=check(binary,directory,layout,n,d,[(*a,*b)])["exact"];cases+=1;planted+=1
            # Also check all compatible deficits for six other orientations.
            for other in range(0,12,2):
                for deficit in range(3):
                    try:layout.prepare(other,deficit)
                    except ValueError as e:
                        if str(e)=="incompatible colors":continue
                        raise
                    solns+=check(binary,directory,layout,other,deficit)["exact"];cases+=1
        layout=L["Layout"](f,(99,11))
        require(len(layout.system.kernel)==1,"nontrivial kernel control")
        solns+=check(binary,directory,layout,0,2)["exact"];cases+=1
        print("literal period-11 controls",cases,"planted pairs",planted,"exact pair occurrences",solns)
        if args.pilot:
            period=L["Field"](59)
            entries=json.loads((HERE/"asymmetric59-pilot.json").read_text())
            keys=[(r['index'],r['signs'],r['deficit']) for r in entries]
            require(keys==sorted(set(keys)) and {i for i,m,d in keys}==set(range(8)),"pilot scope")
            for row,(i,signs,deficit) in zip(entries,keys):
                lay=L["Layout"](period,L["MASKS"][i]);data=lay.prepare(signs,deficit)
                path=directory/"pilot.packet";L["save_packet"](data,path,True)
                output=subprocess.check_output([binary,str(path),"--cyclic"],text=True).strip().split()
                require(output[:2]==["complete","59"],"expected a negative exact pilot")
                result=dict(zip(output[2::2],map(int,output[3::2])))
                require(row==dict(index=i,signs=signs,deficit=deficit,**result) and result['phases']==result['expected']==536870913 and result['exact']==0,"pilot census disagreement")
            print('exact period-59 tasks',len(keys),'balanced candidates',sum(r['balanced'] for r in entries),'exact pairs',sum(r['exact'] for r in entries))
if __name__=="__main__":main()
