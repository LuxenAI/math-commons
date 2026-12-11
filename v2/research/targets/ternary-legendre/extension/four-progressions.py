"""Exact four-change template classification and small prime checks."""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt
from hashlib import sha256
from pathlib import Path
import json
import subprocess

ROOT=Path(__file__).resolve().parent
SHAPES=("0123","0124","0134")
ARROWS=((0,1),(2,1),(2,0),(1,0),(1,2),(0,2))


def require(ok,description):
    if not ok:
        raise ArithmeticError(description)


def positions(label):
    return tuple(map(int,label.split(".") if "." in label else label))


def shape_label(sites):
    return ("." if max(sites)>=10 else "").join(map(str,sites))


@lru_cache(None)
def all_shapes(p):
    standardized=set()
    for a,b in combinations(range(2,p),2):
        s=(0,1,a,b)
        standardized.add(min(tuple(sorted((i-j)*pow((k-j)%p,-1,p)%p for i in s))
                             for j,k in permutations(s,2)))
    output={}
    for s in standardized:
        reps=[tuple(sorted(d*(i-j)%p for i in s)) for j in s for d in range(1,p)]
        shortest=min(reps,key=lambda x:(x[-1],x))
        orbit_size=p*(p-1)//reps.count(s)
        label=shape_label(shortest)
        require(label not in output,"duplicate support orbit")
        output[label]=orbit_size
    require(sum(output.values())==p*(p-1)*(p-2)*(p-3)//24,"incomplete support census")
    return output


def balanced(p,exponents):
    h=(p+1)//3
    x,y=zip(*(ARROWS[e] for e in exponents))
    for u in range(3):
        common=[h-(i==u)-x.count(i) for i in range(3)]
        if min(common)>=0 and sorted(n+y.count(i) for i,n in enumerate(common))==[h-1,h,h]:
            return True
    return False


@lru_cache(None)
def shapes(p,width):
    normalized=set()
    for a,b in combinations(range(1,width),2):
        sites=(0,a,b,width)
        candidates=(tuple(sorted(d*(i-j)%p for i in sites)) for d in range(1,p) for j in sites)
        shortest=min(candidates,key=lambda x:(x[-1],x))
        if shortest[-1]==width:
            normalized.add("".join(map(str,shortest)))
    return sorted(normalized)


@lru_cache(None)
def templates(p,pattern):
    sites=positions(pattern)
    perms=[tuple(sites.index(j) for j in images)
           for j,k in permutations(sites,2)
           if set(images:=tuple((j+(k-j)*pow(sites[1]-sites[0],-1,p)*(x-sites[0]))%p for x in sites))==set(sites)]
    keys=set()
    for tail in product(range(6),repeat=3):
        exps=(0,*tail)
        if balanced(p,exps):
            keys.add(min(tuple(sign*(exps[j]-exps[perm[0]])%6 for j in perm)
                         for perm in perms for sign in (-1,1)))
    return sorted(keys)


def reciprocal(p,pattern,key):
    d={j:(e+2)%3 for j,e in zip(positions(pattern),key)}
    for center in range(p):
        if {(center-j)%p for j in d}!=set(d):
            continue
        products={(v+d[(center-j)%p])%3 for j,v in d.items()}
        if len(products)==1:
            return True
    return False


def small_prime(n):
    return n>=2 and all(n%j for j in range(2,isqrt(n)+1))


@lru_cache(None)
def split_places(p,maxq):
    places=[]
    for q in range(3*p+1,maxq+1,3*p):
        if small_prime(q):
            def root(order):
                return next(v for x in range(2,q) if (v:=pow(x,(q-1)//order,q))!=1)
            places.append((q,root(p),root(3)))
    return places


def field_product(x,y):
    return 0 if not x or not y else (x+y-2)%3+1


def unit_at_primitive(p,pattern,key):
    d=[0]*(positions(pattern)[-1]+1)
    for j,e in zip(positions(pattern),key):
        d[j]=(e+2)%3+1
    f=[1]*p
    while d:
        while len(f)>=len(d):
            c=field_product(f[-1],field_product(d[-1],d[-1]))
            z=len(f)-len(d)
            for i,v in enumerate(d):
                f[z+i]^=field_product(c,v)
            while f and not f[-1]:
                f.pop()
        f,d=d,f
    return len(f)==1


def square_failure(p,pattern,key):
    if not reciprocal(p,pattern,key) or not unit_at_primitive(p,pattern,key):
        return None
    sites=positions(pattern)
    for q,z,omega in split_places(p,30000):
        for j in range(1,p):
            def value(s):
                return sum(pow(-omega,s*e,q)*pow(z,s*j*k,q) for k,e in zip(sites,key))%q
            h=(4*(p+1)-3*value(1)*value(-1))%q
            if pow(h,(q-1)//2,q)==q-1:
                return [q,z,omega,j,h]
    return None


def packed_key(key):
    return ''.join(map(str,key))


def brute(p,pattern,key):
    sites=positions(pattern)
    x,y=[0]*p,[0]*p
    for i,e in zip(sites,key):
        x[i],y[i]=ARROWS[e]
    rest=sorted(set(range(p))-set(sites))
    h=(p+1)//3;want=[2*h-2,2*h,2*h]
    joined=0
    pairs=set()
    for digits in product(range(3),repeat=len(rest)):
        for i,d in zip(rest,digits):x[i]=y[i]=d
        if any(sorted(w.count(i) for i in range(3))!=[h-1,h,h] for w in (x,y)):continue
        exact=True
        for l in range(1,(p+1)//2):
            counts=[0,0,0]
            for w in (x,y):
                for i in range(p):counts[(w[(i+l)%p]-w[i])%3]+=1
            if any(v%2 for v in counts) or (l<=2 and counts!=want):break
            exact &= counts==want
        else:
            joined+=1
            if exact:
                pairs.add(tuple(sum(1<<i for i,v in enumerate(x) if v==d) for d in (0,1)))
    return joined,pairs


def run(binary,p,pattern,key,seam,rank=False):
    phase=packed_key(key)
    args=[str(binary),str(p),pattern,phase,str(seam)]+(["--rank"] if rank else [])
    result=subprocess.run(args,text=True,capture_output=True,check=True)
    lines=result.stdout.splitlines()
    require(bool(lines),"empty solver output")
    summary=lines[-1].split()
    require(len(summary)==9 and summary[:5]==["complete",str(p),pattern,phase,str(seam)],"coverage")
    counts=list(map(int,summary[5:]))
    pairs=set()
    for line in lines[:-1]:
        f=line.split()
        require(len(f)==6 and f[:4]==["pair",str(p),pattern,phase],"wrong pair output")
        pairs.add(tuple(map(int,f[4:])))
    require(len(pairs)==counts[-1]==len(lines)-1,"duplicate pair or hit count")
    return counts,pairs


def controls(binary):
    joined=hits=excluded=0
    for p in (5,11):
        for pattern in SHAPES:
            keys=templates(p,pattern) if p==5 else templates(p,pattern)[::3]
            keys=[*keys,(0,0,0,0),(0,1,0,5)]
            for key in keys:
                n,pairs=brute(p,pattern,key)
                for seam in {0,(p-1)//2-1}:
                    for rank in (False,True):
                        counts,observed=run(binary,p,pattern,key,seam,rank)
                        require((counts[-2],observed)==(n,pairs),f"small search mismatch {p} {pattern} {key} {seam}")
                f=square_failure(p,pattern,key)
                require(not(f and pairs),"rejected genuine small pair")
                excluded+=bool(f);joined+=n;hits+=len(pairs)
    require(hits>0 and joined>=hits and excluded>0,"unresponsive controls")
    print("small controls",joined,"joins",hits,"genuine pairs",excluded,"square exclusions")


def eisenstein_product(x,y,m):
    a,b=x;c,d=y
    return ((a*c-b*d)%m,(a*d+b*c-b*d)%m)


def eisenstein_power(x,n,m):
    y=(1,0)
    while n:
        if n%2:y=eisenstein_product(y,x,m)
        x=eisenstein_product(x,x,m);n//=2
    return y


@lru_cache(None)
def lifted_tables(p,q):
    require(small_prime(q) and q%(3*p)==3*p-1,"inert witness prime")
    modulus=q*q
    z=next(root for b in range(1,q)
           if (root:=eisenstein_power((1,b),(modulus-1)//p,q)) not in ((0,0),(1,0)))
    z=eisenstein_power(z,modulus,modulus)
    require(eisenstein_power(z,p,modulus)==(1,0) and (z[0]%q,z[1]%q)!=(1,0) and
            eisenstein_product(z,(z[0]-z[1],-z[1]),modulus)==(1,0),"incorrect unit lift")
    table=[]
    for j in range(p):
        a,b=eisenstein_power(z,j,modulus)
        trace=[]
        for _ in range(6):
            trace.append((2*a-b)%modulus)
            a,b=b%modulus,(b-a)%modulus
        table.append(trace)
    return table


def inert_value(p,label,key,q,j):
    sites=positions(label)
    tr=lifted_tables(p,q)
    return (4*(p+1)//3-4-sum(tr[(sites[b]-sites[a])*j%p][(key[b]-key[a])%6]
                              for a,b in combinations(range(4),2)))%(q*q)


def global_sieve(binary,p,cap):
    labels=sorted(all_shapes(p))
    rows=[(label,key) for label in labels for key in templates(p,label)]
    lines=[' '.join(map(str,positions(label)))+' '+packed_key(key)+'\n' for label,key in rows]
    result=subprocess.run([str(binary),"--sieve",str(p),str(cap)],input=''.join(lines),
                          text=True,check=True,capture_output=True).stdout
    out=result.splitlines()
    require(bool(out) and out[-1].split()[:4]==['sieve',str(p),str(cap),str(len(rows))],"sieve completeness")
    admitted=set(rows);witnesses={}
    for line in out[:-1]:
        parts=line.split()
        require(len(parts)==9 and parts[0]=="witness","malformed inert witness")
        label=shape_label(tuple(map(int,parts[1:5])))
        key=tuple(map(int,parts[5]));q,j,res=map(int,parts[6:])
        require((label,key) in admitted and (label,key) not in witnesses and 1<=j<p and q<=cap,"invalid witness label")
        require(inert_value(p,label,key,q,j)==res and res%q==0 and 0<res<q*q,"invalid inert obstruction")
        witnesses[(label,key)]=(q,j,res)
    require(int(out[-1].split()[-1])==len(witnesses),"bad sieve count")
    return witnesses,sha256(result.encode()).hexdigest()


def verify(binary,replay,want_p,want_shape):
    ledger=json.loads((ROOT/"four-progressions.json").read_text())
    for p in (53,59):
        if want_p and want_p!=p:continue
        data=ledger[str(p)];scope=data["full_diameter"]
        labels=all_shapes(p)
        w,digest=global_sieve(binary,p,data["inert_cap"])
        require(digest==data["inert_sha256"] and len(w)==data["inert_exclusions"],"global sieve receipt mismatch")
        expected={(s,packed_key(k)) for s in labels if positions(s)[-1]<=scope for k in templates(p,s)}
        rows=data["runs"]
        require(len(rows)==len(expected) and {(r["pattern"],r["phases"]) for r in rows}==expected,"short coverage mismatch")
        for r in rows:
            shape=r["pattern"];key=tuple(map(int,r["phases"]))
            if want_shape and shape!=want_shape:continue
            if "square" in r:
                require(square_failure(p,shape,key)==r["square"],"square witness mismatch")
            elif "inert" in r:
                require(tuple(r["inert"])==w.get((shape,key)),"short inert witness mismatch")
            elif replay:
                counts,pairs=run(binary,p,shape,key,r["seam"],r.get("rank",False))
                require(counts==r["counts"] and not pairs,"join receipt mismatch")
            else:
                require(len(r["counts"])==4 and r["counts"][-1]==0,"invalid join receipt")
        print(p,"verified geometric coverage and local certificates",len(expected),"short keys,",len(w),"global inert exclusions",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--list',action='store_true')
    parser.add_argument('--controls',type=Path,metavar="EXECUTABLE")
    parser.add_argument('--check',type=Path,metavar="EXECUTABLE",help="verify exact cover and local norm witnesses")
    parser.add_argument('--replay',type=Path,metavar="EXECUTABLE",help="also rerun all included finite joins")
    parser.add_argument('--p',type=int,choices=(53,59))
    parser.add_argument('--shape')
    args=parser.parse_args()
    if args.check or args.replay:
        verify((args.check or args.replay).resolve(),bool(args.replay),args.p,args.shape)
    if args.controls:
        controls(args.controls.resolve())
    if args.list:
        for p in (53,59):
            for pattern in SHAPES:
                all_keys=templates(p,pattern)
                ruled=[k for k in all_keys if square_failure(p,pattern,k)]
                print(p,pattern,len(all_keys),"reciprocal squares excluded",len(ruled))
