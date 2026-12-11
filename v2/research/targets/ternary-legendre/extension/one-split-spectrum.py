"""Check the spectrum of a word with one unequal opposed pair at an ordinary reflection."""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
import hashlib
import json
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
SCALE = 1 << 36


def need(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(None)
def grids():
    source = runpy.run_path(str(HERE / "winding-construction.py"))
    return source["certified_grids"]("winding-construction-runs.cpp", 1 << 24)


@lru_cache(None)
def physical_grid(p):
    """Each entry is 2*SCALE times a cosine with error at most one integer unit."""
    from fractions import Fraction
    lib = runpy.run_path(str(HERE / "even-windings53.py"))
    lo, hi = lib["pi_interval"](64)
    tab = []
    order = 3*p
    for j in range(order//2+1):
        theta = 2*j*(lo+hi)/(2*order)
        a, b = lib["taylor"](theta, False, 64)
        eps = j*(hi-lo)/order
        a = 2*SCALE*(a-eps)
        b = 2*SCALE*(b+eps)
        v = ((a+b)/2 + Fraction(1,2)).__floor__()
        need(v-1 < a <= b < v+1, "physical cosine enclosure")
        tab.append(v)
    return [tab[min(j,order-j)] for j in range(order)]


def digits(p, anchor, deficient):
    return tuple(0 if anchor >> j & 1 else 1 if deficient >> j & 1 else 2 for j in range(p))


def directed(p, word):
    return [tuple(sum((word[(j+s)%p]-word[j])%3 == d for j in range(p)) for d in range(3))
            for s in range(1,(p+1)//2)]


def physical_verdict(p, pos):
    table = physical_grid(p)
    error = p*(p-1)//2
    bound = 2*(p+1)*SCALE
    unclear = False
    for k in range(1,p):
        value = p*SCALE + sum(n*table[(3*k*s+p*d)%(3*p)]
                              for s,counts in enumerate(pos,1) for d,n in enumerate(counts))
        if value-error > bound:
            return False
        unclear |= value+error > bound
    if not unclear:
        return True
    # A rational upper endpoint near an equality is settled in the cyclotomic ring.
    # Phi_(3p)(z) = (1+z^p+z^(2p))/(1+z+z^2), valid for p != 3.
    numerator = [int(i in (0,p,2*p)) for i in range(2*p+1)]
    phi = [0]*(2*p-1)
    for j in range(len(phi)-1,-1,-1):
        phi[j] = numerator[j+2]
        for i in (j,j+1,j+2):
            numerator[i] -= phi[j]
    need(not any(numerator), "cyclotomic quotient")
    for k in range(1,p):
        value = p*SCALE + sum(n*table[(3*k*s+p*d)%(3*p)]
                              for s,counts in enumerate(pos,1) for d,n in enumerate(counts))
        if value+error <= bound:
            continue
        coeff = [0]*(3*p)
        coeff[0] = p-2*(p+1)
        for s,counts in enumerate(pos,1):
            for d,n in enumerate(counts):
                j = (3*k*s+p*d)%(3*p)
                coeff[j] += n
                coeff[-j] += n
        for j in range(len(coeff)-len(phi),-1,-1):
            v = coeff[j+len(phi)-1]
            for i,c in enumerate(phi):
                coeff[j+i] -= v*c
        need(not any(coeff), "increase the physical grid precision for a nonequal boundary")
    return True


def check_word(p, run, a, b, physical=False):
    h = (p+1)//3
    need(0<=a<1<<p and 0<=b<1<<p and not a&b, "word masks")
    w = digits(p,a,b)
    need(w.count(0)==h and w.count(1)==h-1 and w[0]==2 and (w[1],w[-1])==(1,2),
         "normalized word composition")
    need(all(w[i]==w[-i] for i in range(2,(p+1)//2)), "unexpected additional split")
    if physical:
        pos = directed(p,w)
        skew = [(x-y)//3 for _,x,y in pos]
        need(all(x-y==3*s for (_,x,y),s in zip(pos,skew)), "winding divisibility")
        # For the convention new site minus old site, skew is A(s-1)-A(s+1).
        need(skew==[int(w[s-1]==0)-int(w[s+1]==0) for s in range(1,(p+1)//2)],
             "physical winding disagrees with the derivative")
        need(sum(z!=0 for z in skew)==run, "wrong number of nonreal lags")
        return physical_verdict(p,pos)
    return None


def literal(p):
    h = (p+1)//3
    avail = set(range(2,(p+1)//2))
    ans = set()
    for sites in combinations(sorted(avail),h//2):
        a = sum((1<<j)|(1<<(p-j)) for j in sites)
        for ones in combinations(sorted(avail-set(sites)),(h-2)//2):
            b = 2+sum((1<<j)|(1<<(p-j)) for j in ones)
            pos = directed(p,digits(p,a,b))
            r = sum(x!=y for _,x,y in pos)
            if check_word(p,r,a,b,True):
                ans.add((r,a,b))
    return ans


def read_log(lines,p,check_six=False):
    rows = Counter()
    small = set()
    counts = {}
    digest = hashlib.sha256()
    for line in lines:
        f = line.split()
        if f[:1]==["row"]:
            need(len(f)==4, "bad row syntax")
            r,a,b = map(int,f[1:])
            rows[r] += 1
            digest.update((" ".join(f)+"\n").encode("ascii"))
            if r<=6 or p<=17:
                need((r,a,b) not in small, "duplicate low-winding row")
                if check_six or p<=17:
                    verdict = check_word(p,r,a,b,True)
                    need(verdict, "outward candidate outside the exact physical ceiling")
                small.add((r,a,b))
        else:
            need(f[::2]==["runs","total","assigned_anchors","anchor_power","balanced_words","possible_words"],
                 "bad run summary")
            r,total,assigned,power,balanced,passing = map(int,f[1::2])
            h = (p+1)//3
            need(r not in counts and r%2==0 and
                 total==comb(h//2-1,r//2-1)*comb((p-1)//2-h//2,r//2), "run composition")
            need(0<=passing<=balanced and 0<=power<=assigned<=total and passing==rows[r],
                 "run summary inconsistent with rows")
            free = (p-1)//2-1-h//2
            need(balanced==power*comb(free,free//2), "balanced filling count")
            counts[r] = (total,assigned,power,balanced,passing)
    need(set(rows)<=set(counts) and sorted(counts)==list(range(2,max(counts)+1,2)), "missing run level")
    return counts,small,digest.hexdigest()


def controls(binary):
    for p in (5,11,17):
        args = [str(binary.resolve()),str(p),str(p),"digits"]
        output = subprocess.run(args,input=" ".join(map(str,grids()[p]))+"\n",
                                text=True,check=True,capture_output=True).stdout
        counts,rows,_ = read_log(output.splitlines(),p,True)
        direct = literal(p)
        need(rows==direct and all(v[0]==v[1] for v in counts.values()), "literal physical census")
        print(p,"physical Fourier-feasible normalized words",len(rows))


def audit(p,paths,check_six):
    totals = {}
    hashes = []
    low = set()
    for path in paths:
        with path.open() as f:
            counts,small,digest = read_log(f,p,check_six)
        need(not low&small, "overlapping low-winding shards")
        low |= small
        hashes.append(digest)
        if totals:
            need(set(totals)==set(counts), "different run levels between shards")
        for r,(total,assigned,power,balanced,passing) in counts.items():
            v = totals.setdefault(r,[total,0,0,0,0])
            need(v[0]==total, "inconsistent declared anchors")
            for j,n in enumerate((assigned,power,balanced,passing),1):
                v[j] += n
    need(all(v[0]==v[1] for v in totals.values()), "incomplete combined anchor counts")
    return {"p":p,"scale":1<<24,"shard_row_sha256":hashes,
            "columns":["anchors","anchor_power","balanced_words","possible_words"],
            "runs":{str(r):[v[0],*v[2:]] for r,v in sorted(totals.items())},
            "low_winding_words":len(low)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--grid",type=int)
    mode.add_argument("--controls",type=Path)
    mode.add_argument("--audit",nargs="+",type=Path)
    ap.add_argument("--period",type=int,choices=(53,59))
    ap.add_argument("--check-six",action="store_true")
    ap.add_argument("--write",type=Path)
    ap.add_argument("--compare",type=Path)
    args = ap.parse_args()
    if args.grid:
        print(*grids()[args.grid])
    elif args.controls:
        controls(args.controls)
    else:
        need(args.period in (53,59), "choose a target period")
        out = audit(args.period,args.audit,args.check_six)
        if args.write:
            args.write.write_text(json.dumps(out,indent=2)+"\n")
        if args.compare:
            need(out==json.loads(args.compare.read_text())[str(args.period)], "complete receipt mismatch")
        print(json.dumps(out))

if __name__=="__main__":
    main()
