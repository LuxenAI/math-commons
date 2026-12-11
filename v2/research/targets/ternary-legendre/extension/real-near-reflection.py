"""Enumerate ternary rows with few opposed unequal pairs and real autocorrelation."""
import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
PALETTE = tuple(permutations(range(3),2))


def need(test, message):
    if not test:
        raise ValueError(message)


def transformed(pattern, p, unit, swap):
    image = []
    perm = (0,2,1) if swap else (0,1,2)
    for j, a, b in pattern:
        s = j*unit % p
        if 2*s > p:
            s, a, b = p-s, b, a
        image.append((s,perm[a],perm[b]))
    return tuple(sorted(image))


def canonical(pattern, p):
    return min(transformed(pattern,p,pow(sign*j,-1,p),swap)
               for j,a,b in pattern for sign in (1,-1) for swap in (False,True))


def patterns(p, k):
    h = (p+1)//3
    sizes = (h-1,h,h)
    if k<2:
        return
    symbol = (0,1,-1)
    inverses = [pow(symbol[a]-symbol[b],-1,p) for a,b in PALETTE]
    def balanced_positions():
        for other in combinations(range(2,(p+1)//2),k-2):
            prefix = (1,)+other
            for old in product(PALETTE,repeat=k-1):
                moment = sum(j*(symbol[a]-symbol[b]) for j,(a,b) in zip(prefix,old))
                for edge, inv in zip(PALETTE,inverses):
                    j = -moment*inv%p
                    if prefix[-1]<j<=(p-1)//2:
                        yield prefix+(j,), old+(edge,)
    for positions, edges in balanced_positions():
        counts = [0,0,0]
        for a,b in edges:
            counts[a] += 1
            counts[b] += 1
        if 0 in counts:
            continue
        free = [s-n for s,n in zip(sizes,counts)]
        if min(free)<0 or sum(n%2 for n in free)!=1:
            continue
        pattern = tuple((j,a,b) for j,(a,b) in zip(positions,edges))
        if pattern == canonical(pattern,p):
            yield pattern


def rotate(a, j, p):
    j %= p
    return ((a<<j)&((1<<p)-1)) | (a>>(p-j))


def popcount(x):
    return bin(x).count("1")


def integer_profile(p, first, second):
    full = (1<<p)-1
    third = full^first^second
    need(first&second==0 and sorted(map(popcount,(first,second,third)))==[(p+1)//3-1,(p+1)//3,(p+1)//3],
         "candidate has invalid composition")
    result = []
    for j in range(1,(p+1)//2):
        need(popcount(first&rotate(second,j,p))==popcount(first&rotate(second,-j,p)), "nonreal candidate")
        result.append(sum(popcount(x&rotate(x,j,p)) for x in (first,second,third)))
    return result


def literal(p, pattern, cos):
    h = (p+1)//3
    digits = [-1]*p
    for j,a,b in pattern:
        digits[j],digits[-j] = a,b
    symmetric = [j for j in range(1,(p+1)//2) if digits[j]<0]
    counts = Counter()
    survivors = []
    for center in range(3):
        for values in product(range(3),repeat=len(symmetric)):
            digits[0] = center
            for j,c in zip(symmetric,values):
                digits[j]=digits[-j]=c
            if [digits.count(i) for i in range(3)]!=[h-1,h,h]:
                continue
            if any(sum((digits[(i+j)%p]-d)%3==1 for i,d in enumerate(digits)) !=
                   sum((digits[(i+j)%p]-d)%3==2 for i,d in enumerate(digits)) for j in range(1,p)):
                continue
            counts["real"] += 1
            a,b = [sum(1<<i for i,d in enumerate(digits) if d==c) for c in (0,1)]
            profile = integer_profile(p,a,b)
            coeff = [3*v-p for v in profile]
            powers = [p*(1<<24)+sum(q*cos[min(i*j%p,p-i*j%p)] for i,q in enumerate(coeff,1))
                      for j in range(1,(p+1)//2)]
            margin = sum(map(abs,coeff))
            if max(powers)-margin > 2*(p+1)*(1<<24):
                continue
            survivors.append((a,b))
    return counts["real"], sorted(survivors)


def literal_patterns(p,k):
    h=(p+1)//3
    found=set()
    for zeros in combinations(range(p),h-1):
        free=sorted(set(range(p))-set(zeros))
        for ones in combinations(free,h):
            colors=[0 if j in zeros else 1 if j in ones else 2 for j in range(p)]
            if any(sum((colors[(j+s)%p]-d)%3==1 for j,d in enumerate(colors)) !=
                   sum((colors[(j+s)%p]-d)%3==2 for j,d in enumerate(colors))
                   for s in range(1,(p+1)//2)):
                continue
            pattern=tuple((j,colors[j],colors[-j]) for j in range(1,(p+1)//2) if colors[j]!=colors[-j])
            if len(pattern)==k:
                images=[transformed(pattern,p,u,sw) for u in range(1,p) for sw in (False,True)]
                found.add(min(v for v in images if v[0][0]==1))
    return found


def run(p, k, binary, controls):
    grid = runpy.run_path(str(HERE/"winding-construction.py"))["certified_grids"](
        "winding-construction-runs.cpp",1<<24)[p]
    layouts = list(patterns(p,k))
    rows = [" ".join(map(str,grid))]
    for pattern in layouts:
        rows.append(" ".join(str(v) for edge in pattern for v in edge))
    output = subprocess.check_output([str(binary.resolve()),str(p),str(k)],
                                      input="\n".join(rows)+"\n",text=True)
    stats = Counter()
    by = {}
    solutions = []
    for line in output.splitlines():
        fields = line.split()
        index = int(fields[1])
        if fields[0]=="row":
            pair = tuple(map(int,fields[2:]))
            need(len(pair)==2,"invalid row masks")
            integer_profile(p,*pair)
            solutions.append((index,*pair))
        elif fields[0]=="case":
            need(index not in by and len(fields)==6,"duplicate or malformed case")
            by[index] = tuple(map(int,fields[2:]))
            for name, number in zip(("binary","weights","real","fourier"),by[index]):
                stats[name] += number
        else:
            raise ValueError("unexpected output")
    need(set(by)==set(range(len(layouts))),"incomplete pattern traversal")
    for i,pattern in enumerate(layouts):
        got = sorted((a,b) for t,a,b in solutions if i==t)
        need(len(got)==len(set(got))==by[i][-1],"duplicate or missing Fourier candidate")
        if controls:
            exact, rows = literal(p,pattern,grid)
            need(exact==by[i][2] and rows==got,"digit enumeration disagrees")
    if controls:
        need({layouts[i] for i in by if by[i][2]}==literal_patterns(p,k),
             "complete small-word census found a missing or extraneous layout")
    return {"p":p,"splits":k,"templates":len(layouts),"totals":dict(stats),
            "fourier_rows":[[list(layouts[i]),a,b] for i,a,b in solutions]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("--period",type=int,choices=(5,11,53,59),required=True)
    parser.add_argument("--splits",type=int,choices=range(1,6),required=True)
    parser.add_argument("--controls",action="store_true")
    parser.add_argument("--json",type=Path)
    args=parser.parse_args()
    need(not args.controls or args.period<=11,"literal positive controls are small")
    result=run(args.period,args.splits,args.binary,args.controls)
    if args.json:
        args.json.write_text(json.dumps(result,indent=2)+"\n")
    print(result["p"],result["splits"],result["templates"],result["totals"])


if __name__ == "__main__":
    main()
