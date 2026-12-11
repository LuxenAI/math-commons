"""Verify complete split-prime census outputs and all reported colorings."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations, product
from pathlib import Path


STAGES = {
    11: (8,5,5,5,5,5,5,5),
    23: (704,73,73,42,28,20,12,7,5,5,5,5,4,4),
    47: (87088976,4038917,4038917,1510773,562869,211599,78830,29659,11247,4308,
         1672,625,267,111,47,23,12,8,6,4,4,4,4,4,4,4),
}
STAGES[59]=(40191385244,1401474603,1401474603,467212520,155210961,51841474,17253795,5773751,
            1925890,646124,215836,72807,24440,8345,2749,922,292,97,36,15,9,8,7,5,4,4,4,4,4,4,4,4)
SHAPES = {
    59: {28:(1,29,29),29:(29,30),57:(1,58)},
    11: {3:(3,4,4),4:(1,5,5),5:(5,6),9:(1,10)},
    23: {10:(1,11,11),11:(11,12),21:(1,22)},
    47: {22:(1,23,23),23:(23,24),45:(1,46)},
}
ORBITS = {11:2,23:176,47:21772244,59:493}


def need(b,why):
    if not b:raise ValueError(why)


def agrees(w,s):
    return sum(a==b for a,b in zip(w,w[s:]+w[:s]))


def verify(n,file,brute=False):
    counts=None; outer=None; rows={}
    for line in file.read_text(encoding="ascii").splitlines():
        t=line.split()
        if t[0]=="length":
            need(len(t)==7 and t[1]==str(n) and t[2]=="outer" and t[4]=="generator" and outer is None,
                 "coverage header")
            outer=int(t[3])
        elif t[0]=="counts":
            need(counts is None,"duplicate footer");counts=tuple(map(int,t[1:]))
        elif t[0]=="hit":
            need(len(t)==6,"hit record")
            mode,i,j,v=map(int,t[1:5]);word=t[5]
            key=(mode,i,j);need(key not in rows and len(word)==n and set(word)<=set("012"),"bad hit")
            need({agrees(word,s) for s in range(1,n)}=={v} and
                 tuple(sorted(Counter(word).values()))==SHAPES[n][v],"bad word")
            rows[key]=word,v
        else:raise ValueError("unexpected record")
    need(outer==ORBITS[n] and counts==STAGES[n] and len(rows)==counts[-1],"incomplete enumeration")
    classes={}
    for w,v in rows.values():
        if v in classes and w in classes[v]:continue
        need(v not in classes,"unexpected second orbit at the same index")
        orbit=set()
        for a in range(1,n):
            for b in range(n):
                z="".join(w[(a*j+b)%n] for j in range(n))
                for perm in permutations("012"):orbit.add(z.translate(str.maketrans("012","".join(perm))))
        classes[v]=orbit
    need(set(classes)==set(SHAPES[n]),"missing family")
    for v in sorted(classes):
        print(n,v,SHAPES[n][v],len(classes[v]),min(classes[v]))
    if brute:
        need(n==11,"direct enumeration is for length 11")
        all_nonconstant=set().union(*classes.values())
        for row in product("012",repeat=n):
            w="".join(row)
            if len(set(w))==1:continue
            v=agrees(w,1)
            ok=all(agrees(w,s)==v for s in range(2,(n+1)//2))
            need(ok==(w in all_nonconstant),"direct census disagrees")
        print("all 177147 labeled words checked directly")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("n",type=int,choices=sorted(STAGES));p.add_argument("file",type=Path)
    p.add_argument("--brute",action="store_true")
    args=p.parse_args();verify(args.n,args.file,args.brute)
