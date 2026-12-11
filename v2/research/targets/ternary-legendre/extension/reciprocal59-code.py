"""Verify the period-59 centered code using a dual character sum over a different field model."""
from argparse import ArgumentParser
from collections import Counter
from importlib.util import spec_from_file_location, module_from_spec
from math import comb
from pathlib import Path


def need(b,why):
    if not b: raise ArithmeticError(why)


def source():
    p=Path(__file__).resolve().with_name("reciprocal59.py")
    spec=spec_from_file_location("primitive_factor",p)
    s=module_from_spec(spec);spec.loader.exec_module(s)
    return s


def dual_rows(cols):
    pivot={}; selected=[]
    for h in range(58):
        row=((1<<58) if h==0 else 0) | sum(((col[c]>>h)&1)<<(j+offset)
                   for j,col in enumerate(cols) for c,offset in [(1,0),(2,29)])
        z=row
        while z:
            i=z.bit_length()-1
            if i not in pivot:
                pivot[i]=z;selected.append(row);break
            z^=pivot[i]
    need(len(selected)==29, "dimension of check row space")
    return selected


def parse(lines,kind):
    counts={}; reps=[]
    for line in lines:
        keys=line.split()
        if keys and keys[0]==kind:
            c,k,n=map(int,keys[1:])
            need(c in (0,1) and 0<=k<=29 and n>=0 and (c,k) not in counts,"duplicate/out-of-range bin")
            counts[c,k]=n
        elif keys and keys[0]=="rep" and kind=="count":
            reps.append(tuple(map(int,keys[1:])))
        else: raise ValueError("unexpected record")
    need(len(counts)==60,"missing bins")
    return counts,reps


def coefficient(k,j):
    return sum((-1)**i*3**(k-i)*comb(j,i)*comb(29-j,k-i)
               for i in range(max(0,k-29+j),min(j,k)+1))


def verify(a,b,cap,cols):
    counts,reps=parse(a.read_text().splitlines(),"count")
    chars,_=parse(b.read_text().splitlines(),"dual")
    need(sum(chars.values())==1<<29 and chars[0,0]==1 and chars[1,0]==0,"dual coverage")
    for c in (0,1):
        need(sum(counts[c,k] for k in range(30))==1<<29,"coset size")
        for k in range(30):
            total=sum((chars[0,j]+(-1)**c*chars[1,j])*coefficient(k,j) for j in range(30))
            need(total==counts[c,k]*(1<<29),"dual weight distribution")
    masks={};by=Counter()
    for weight,c,u,v,period in reps:
        need(0<weight<=cap and 0<=u<1<<29 and 0<=v<1<<29 and c in (0,1),"invalid mask")
        need(weight==c+2*bin(u|v).count("1"),"incorrect full word weight")
        arr=[0]+[((u>>j)&1)+2*((v>>j)&1) for j in range(29)]
        arr+= [((0,1,3,2)[x]) for x in reversed(arr[1:])]
        need(len(arr)==59,"centered positions")
        arr[0]=c
        key=0
        for j,x in enumerate(arr[1:30]):key^=cols[j][x]
        need(key==c,"primitive root residual")
        orbit={tuple(arr[(j*pow(4,i,59))%59] for j in range(1,30)) for i in range(29)}
        canonical=min(orbit);label=(c,canonical)
        need(label not in masks and len(orbit)==period,"duplicate or wrong orbit length")
        masks[label]=weight;by[weight]+=period
    for w in range(1,cap+1):
        c=w%2
        need(by[w]==counts[c,(w-c)//2],"missing short representatives")
    print("60 bins match independent additive-character sums; centered words",sum(counts.values()))
    print("representatives",sorted(Counter(masks.values()).items()))


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--rows",type=Path)
    ap.add_argument("--verify",nargs=2,type=Path,metavar=("DIRECT","DUAL"))
    ap.add_argument("--cap",type=int,default=21)
    args=ap.parse_args()
    cols=source().col_table()
    if args.rows:args.rows.write_text("".join(str(x)+"\n" for x in dual_rows(cols)))
    if args.verify:verify(*args.verify,args.cap,cols)
    if not (args.rows or args.verify):ap.error("choose --rows or --verify")
