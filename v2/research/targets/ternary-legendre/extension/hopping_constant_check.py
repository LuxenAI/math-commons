"""Verify the full constant-agreement census logs for the five prime lengths 5 modulo 12 through 53."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations
from pathlib import Path

COUNTS = {
  5: (2,2,2,2,2),
  17: (26,4,4,3,2,2,2,2,2,2,2),
  29: (5900,1098,1098,520,238,114,59,27,14,11,8,6,6,6,6,6,6),
  41: (90424352,8614396,8614396,3451640,1377374,553492,221964,89940,36456,15024,6046,
       2526,1096,464,208,94,40,24,12,12,10,10,10),
  53: (922302560,36459741,36459741,12999831,4616088,1651361,588646,211177,75861,27240,
       9906,3524,1249,462,160,56,25,13,10,8,6,6,6,6,6,6,6,6,6),
}
SHAPES = {5:{3:(1,4),1:(1,2,2)},17:{15:(1,16),7:(1,8,8)},
          29:{27:(1,28),13:(1,14,14),10:(7,8,14)},
          41:{39:(1,40),19:(1,20,20),16:(5,16,20)},
          53:{51:(1,52),25:(1,26,26),19:(13,14,26)}}


def need(ok,why):
    if not ok:
        raise ValueError(why)


def inspect(n,path):
    rows={}
    counts=None
    coverage=None
    product_mode = n in (5,41)
    for line in path.read_text(encoding="ascii").splitlines():
        w=line.split()
        if w[0]=="counts":
            need(counts is None,"duplicate counts")
            counts=tuple(map(int,w[1:]))
        elif w[0]=="length":
            need(coverage is None and w[1]==str(n),"wrong length")
            if product_mode:
                need(w[2:4]==["primitive","factors"] and w[5]=="per-seed" and len(w)==7
                     and int(w[4])==(1 if n==5 else 5),"wrong component header")
                coverage=int(w[6])
            else:
                need(w[2]=="prime-orbits" and w[4]=="generators" and len(w)==9,"wrong coverage header")
                coverage=int(w[3])
        elif w[0] in ("witness","word"):
            if product_mode:
                need(w[0]=="word" and len(w)==4,"incomplete word")
                i,j,lam=int(w[1]),w[3],int(w[2])
            else:
                need(w[0]=="witness" and len(w)==5,"incomplete witness")
                i,j,lam=map(int,w[1:4])
            x=w[-1]
            need((i,j) not in rows and len(x)==n and set(x)<=set("012"),"invalid or duplicate word")
            hist=Counter(sum(a==x[(k+s)%n] for k,a in enumerate(x)) for s in range(1,n))
            comp=tuple(sorted(Counter(x).values()))
            need(hist=={lam:n-1} and SHAPES[n].get(lam)==comp,"literal difference test")
            rows[i,j]=(x,lam)
        else:
            raise ValueError("unexpected output")
    expected={5:1,17:13,29:590,41:45212176,53:92230256}[n]
    need(coverage==expected and counts==COUNTS[n] and counts[-1]==len(rows),"incomplete census")
    classes={}
    for x,lam in rows.values():
        if lam in classes and x in classes[lam]:continue
        need(lam not in classes,"more than one affine-symbol class at this index")
        expanded=set()
        for a in range(1,n):
            for b in range(n):
                y="".join(x[(a*j+b)%n] for j in range(n))
                for perm in permutations("012"):
                    expanded.add(y.translate(str.maketrans("012","".join(perm))))
        classes[lam]=expanded
    need(set(classes)==set(SHAPES[n]), "missing predicted orbit")
    for lam in sorted(classes):
        print(n,lam,SHAPES[n][lam],len(classes[lam]),min(classes[lam]))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("length",type=int,choices=sorted(COUNTS))
    p.add_argument("log",type=Path)
    a=p.parse_args()
    inspect(a.length,a.log)
