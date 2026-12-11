"""Apply grouped small-prime tests to consecutive affine-53 norm records.

The output preserves 29-byte records and appends the four grouped factors
as length-prefixed little-endian integers. Each group's prime residue
class is fixed, and the residual is recovered by exact division.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import isqrt, prod
from multiprocessing import Pool
from pathlib import Path

from flint import fmpz

from affine53_sieve import LOW, RATIO, need

LIMIT = 317292557
BLOCK = 32768
GROUPS = (1, 107, 211, 317)


def primorials():
    # All residues are taken modulo 318, enforcing oddness.
    heads = []
    for r in GROUPS:
        alive = bytearray([1])*((LIMIT-r)//318+1)
        if r == 1:
            alive[0] = 0
        for p in range(5, isqrt(LIMIT)+1, 2):
            if p % 3 == 0 or p % 53 == 0:
                continue
            i = -r*pow(318,-1,p) % p
            if r+318*i == p:
                i += p
            alive[i::p] = bytes((len(alive)-1-i)//p+1)
        ps = [fmpz(r+318*i) for i,ok in enumerate(alive) if ok]
        print(r, len(ps), "primes", flush=True)
        while len(ps)>1:
            ps = [ps[i]*ps[i+1] for i in range(0,len(ps)-1,2)]+ps[2*(len(ps)//2):]
        x=int(ps[0])
        heads.append(x.to_bytes((x.bit_length()+7)//8,"little"))
    return heads


def init(heads):
    global PRIMES
    PRIMES = [fmpz(int.from_bytes(h,"little")) for h in heads]


def group_parts(norms):
    tree=[list(map(fmpz,norms))]
    while len(tree[-1])>1:
        xs=tree[-1]
        tree.append([xs[i]*xs[i+1] for i in range(0,len(xs)-1,2)]+xs[2*(len(xs)//2):])
    result=[]
    for p in PRIMES:
        rs=[p%tree[-1][0]]
        for xs in reversed(tree[:-1]):
            rs=[rs[i//2]%n for i,n in enumerate(xs)]
        separated=[]
        for n,x in zip(tree[0],rs):
            div=x.gcd(n)
            left=n
            while div!=1:
                left//=div
                div=div.gcd(left)
            separated.append(int(n//left))
        result.append(separated)
    return zip(*result)


def decide(n, a,b,c,d):
    # Classes a,b,c,d are 1,107,52,158 modulo 159 respectively.
    tail, rem=divmod(n,a*b*c*d)
    need(not rem, "group identity")
    if isqrt(d)**2 != d:
        return "odd inert"
    if n//(b*d) < RATIO or a*b*tail<=LOW or n//d < (LOW+1)*RATIO:
        return "coarse size"
    # Forgetting unstripped factors is safe until an actual prime is certified.
    if tail==1:
        return "pass"
    if not fmpz(tail).is_prime():
        return "pass"
    r=tail%159
    if r in (158,):
        return "large inert"
    if r not in (1,52,107):
        return "large residue"
    if r==1:
        if a*b<=LOW and a*c<RATIO:
            return "unsplittable prime"
    elif r==52 and a*b<=LOW:
        return "denominator"
    elif r==107 and a*c<RATIO:
        return "common ideal"
    return "pass"


def package(x):
    a=x.to_bytes((x.bit_length()+7)//8,"little")
    return bytes([len(a)])+a


def chunk(item):
    block, data=item
    need(len(data)%29==0,"truncated C++ record")
    records=[data[i:i+29] for i in range(0,len(data),29)]
    norms=[int.from_bytes(r[13:],"little") for r in records]
    out=bytearray()
    counts=Counter()
    for record,n,g in zip(records,norms,group_parts(norms),strict=True):
        why=decide(n,*g)
        counts[why]+=1
        if why=="pass":
            out.extend(record)
            for x in g:out.extend(package(x))
    return block, bytes(out), counts


def main(args):
    length=args.input.stat().st_size
    need(length%29==0,"bad size")
    n=length//29
    first=args.start*BLOCK
    stop=n if args.blocks is None else min(n,first+args.blocks*BLOCK)
    need(0<=first<stop<=n,"wrong block interval")
    heads=primorials()
    inp=sha256()
    def chunks(src):
        src.seek(first*29)
        for start in range(first,stop,BLOCK):
            data=src.read(29*min(BLOCK,stop-start))
            need(len(data)==29*min(BLOCK,stop-start), "short read")
            inp.update(data)
            yield start//BLOCK,data
    digest,summary=sha256(),Counter()
    with args.input.open("rb") as src, args.output.open("xb") as out, Pool(args.jobs,initializer=init,initargs=(heads,)) as pool:
        # Bound the number of raw or processed buffers that could queue up.
        todo=chunks(src)
        from itertools import islice
        while batch:=list(islice(todo,args.jobs*2)):
            for block,data,counts in pool.imap(chunk,batch):
                out.write(data); digest.update(data); summary.update(counts)
                if block%20==0:print(block,dict(summary),flush=True)
    need(sum(summary.values())==stop-first,"coverage")
    print(json.dumps(dict(start=first,stop=stop,groups=dict(summary),input=inp.hexdigest(),
                          data=digest.hexdigest()),sort_keys=True),flush=True)


if __name__ == "__main__":
    a=ArgumentParser(description=__doc__)
    a.add_argument("input",type=Path); a.add_argument("output",type=Path)
    a.add_argument("--start",type=int,default=0); a.add_argument("--blocks",type=int)
    a.add_argument("--jobs",type=int,default=1)
    main(a.parse_args())
