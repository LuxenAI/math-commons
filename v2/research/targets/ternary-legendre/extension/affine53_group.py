"""Finish a grouped-prime affine-53 interval. Keep first-sieve coverage separate."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product, islice
import json
from math import isqrt, prod
from multiprocessing import Pool
from pathlib import Path
from struct import unpack_from

from flint import fmpz
from affine53_sieve import LOW, RATIO, need
from factor53 import certified
from ideals53 import places

def read(src):
    i=0
    while row:=src.read(29):
        need(len(row)==29,"partial profile")
        d=unpack_from("13b",row)
        n=int.from_bytes(row[13:],"little")
        parts=[]
        for _ in range(4):
            length,=src.read(1)
            need(1<=length<=16,"invalid factor size")
            raw=src.read(length)
            need(len(raw)==length and raw[-1],"invalid grouped factor")
            parts.append(int.from_bytes(raw,"little"))
        i+=1
        yield i,d,n,parts

def factors(n):
    if n==1:return {}
    if certified(n):return {n:1}
    f={int(q):int(e) for q,e in fmpz(n).factor()}
    need(prod(q**e for q,e in f.items())==n and all(map(certified,f)),"incomplete factors")
    return f

def grouped(item):
    index,d,n,(a,b,c,g)=item
    rest,rem=divmod(n,a*b*c*g)
    need(not rem and isqrt(g)**2==g and 0<n<=18**26 and n%159==52 and n%4==3,
         "invalid norm or group")
    # The previous stage obtains a,b,c,g by gcd with four exhaustively
    # sieved, disjoint prime products. No unproved primality is used here.
    far=factors(rest)
    if any(q%53 not in (1,52) for q in far):return "residue",None
    if any(q%159==158 and e%2 for q,e in far.items()):return "inert",None
    forced=b*g*prod(q**e for q,e in far.items() if q%3==2)
    if n<forced*RATIO:return "common ideal",None
    eligible={q:e for q,e in far.items() if q%53==1 and (q%3==2 or n>=forced*q*RATIO)}
    if a*b*prod(q**e for q,e in eligible.items())<=LOW:return "denominator",None
    for part,res in ((b,107),(a,1)):
        for q,e in factors(part).items():
            need(q%159==res,"wrong split subgroup")
            if res==107 or n>=forced*q*RATIO:eligible[q]=e
    if prod(q**e for q,e in eligible.items())<=LOW:return "denominator",None
    profile=d+tuple(-x for x in d)
    active=[place for q,e in sorted(eligible.items()) for place in places(q,e,profile)]
    choices=[range(-v,v+1,2 if q%3==2 else 1) for q,j,v in active]
    out=[]
    for vals in product(*choices):
        terms=[(q,j,t) for (q,j,v),t in zip(active,vals) if t]
        if not terms or terms[0][-1]<0:continue
        extra=prod(q**abs(t) for q,j,t in terms if q%3!=2)
        r=extra*prod(q**abs(t) for q,j,t in terms if q%3==2)
        if r>LOW and r%3==1 and n>=forced*extra*RATIO:out.append(terms)
    return ("survives",(index,d,out)) if out else ("allocation",None)

def run(args):
    h=sha256(); digest=sha256(); counts=Counter(); pats=total=0
    with args.input.open("rb") as src:
        while chunk:=src.read(1024**2):h.update(chunk)
    with args.input.open("rb") as src,args.output.open("xb") as out,Pool(args.jobs) as p:
        it=read(src)
        while batch:=list(islice(it,32768)):
            for name,row in p.imap(grouped,batch,chunksize=64):
                total+=1;counts[name]+=1
                if row is not None:
                    raw=(json.dumps(row)+"\n").encode("ascii")
                    digest.update(raw);out.write(raw);pats+=len(row[2])
            print(total,"profiles checked",pats,"patterns",flush=True)
        foot=dict(norms=h.hexdigest(), data=digest.hexdigest(), counts=dict(counts),patterns=pats,rows=total)
        print(json.dumps(foot,sort_keys=True),flush=True)
        out.write((json.dumps(foot,sort_keys=True)+"\n").encode("ascii"))

if __name__=="__main__":
    a=ArgumentParser(description=__doc__)
    a.add_argument("input",type=Path);a.add_argument("output",type=Path)
    a.add_argument("--jobs",type=int,default=1)
    run(a.parse_args())
