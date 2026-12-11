"""Check and compare real length-53 words under every relative decimation.

Read lines 'word E F [annotations]' from one or more catalogs. Both masks
use decimal integers with bit j for position j; other lines are ignored.
A negative on supplied words implies a family exclusion only after the
independent coverage receipt for that family is verified.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from pathlib import Path
import json


def need(ok,why):
    if not ok:
        raise ValueError(why)


def digits(p,e,f):
    need(0<=e<1<<p and 0<=f<1<<p and e&f==0,"overlap or invalid high bit")
    x=tuple(0 if e>>i&1 else 1 if f>>i&1 else 2 for i in range(p))
    h=(p+1)//3
    need(Counter(x)=={0:h-1,1:h,2:h},"wrong composition")
    return x


def reality(x,root):
    p=len(x); t=1; out=[]
    for _ in range((p-1)//2):
        counts=Counter((x[i]-x[(i+t)%p])%3 for i in range(p))
        need(counts[1]==counts[2],f"nonreal at shift {t}")
        out.append(counts[0]);t=t*root%p
    need(t==p-1,"generator stopped before inversion")
    return tuple(out)


def rotations(x):
    return [x[i:]+x[:i] for i in range(len(x))]


def qinfo(m):
    bits=tuple(((c-17)//2)%2 for c in m)
    degree=next(k for k in (1,2,13,26) if bits[k:]+bits[:k]==bits)
    return (int(any(bits)),degree)


def pair(x,y,u):
    p=len(x);h=(p+1)//3
    z=tuple(y[(u*i)%p] for i in range(p))
    for s in range(1,p):
        c=Counter((w[i]-w[(i+s)%p])%3 for w in (x,z) for i in range(p))
        need(c=={0:2*h-2,1:2*h,2:2*h},f"pair failed at lag {s}: {c}")
    return "".join(map(str,x)),"".join(map(str,z))


def catalog(paths,proper):
    words={}
    for path in paths:
        with path.open() as f:
            for line in f:
                r=line.split()
                if not r or r[0]!="word":continue
                need(len(r)>=3,"truncated word")
                e,v=map(int,r[1:3]); x=digits(53,e,v)
                need(sum(i for i,a in enumerate(x) if a==0)%53==0,"uncentered E")
                need(any(((e>>i)^(e>>(-i%53)))&1 for i in range(1,27)), "reflection-centered E")
                m=reality(x,2)
                if proper:need(qinfo(m)[1]<26,"energy outside the proper subfields")
                fkey=min(v,((1<<53)-1)^v^e)
                words[e,fkey]=(digits(53,e,fkey),m)
    return words


def verify_catalog(paths,proper,closest):
    words=catalog(paths,proper)
    by=defaultdict(list)
    for key,(x,m) in words.items():
        by[min(rotations(m))].append(key)
    cats=Counter(qinfo(m) for x,m in words.values())
    print("distinct unordered colorings",len(words),"agreement-profile orbits",len(by),
          "energy nonzero/degree",sorted(cats.items()))
    tested,hit=0,0
    for key,(x,m) in words.items():
        mate=tuple(34-c for c in m)
        for other in by.get(min(rotations(mate)),[]):
            if other<key:continue
            y,n=words[other]
            for k,q in enumerate(rotations(n)):
                tested+=1
                if q!=mate:continue
                result=pair(x,y,pow(2,k,53));hit+=1
                print("pair",*result)
    print("confirmed complementary alignments",hit)
    if closest and words:
        best=None;where=None
        for a,b in combinations_with_replacement(by,2):
            # The sum is unchanged by a common rotation. Positions up to sign
            # have multiplicity two; all individual autocorrelations are real.
            for k,bb in enumerate(rotations(b)):
                err=2*sum((3*(u+v-34)//2)**2 for u,v in zip(a,bb))
                if best is None or err<best:best=err;where=(a,b,k)
        print("minimum squared complex residual over all 52 lags",best)
        a,b,k=where
        ka,kb=by[a][0],by[b][0];x,m=words[ka];y,n=words[kb]
        shifts=[t for t,nn in enumerate(rotations(n)) if
                2*sum((3*(u+v-34)//2)**2 for u,v in zip(m,nn))==best]
        need(shifts,"unrecoverable profile representatives")
        u=pow(2,shifts[0],53); yy=tuple(y[i*u%53] for i in range(53))
        err=0; residuals=Counter()
        for s in range(1,53):
            c=Counter((z[i]-z[(i+s)%53])%3 for z in (x,yy) for i in range(53))
            # At omega, C+2=(c0+2-c2)+(c1-c2)omega.
            v,w=c[0]+2-c[2],c[1]-c[2]
            sq=v*v-v*w+w*w;err+=sq;residuals[sq]+=1
        need(err==best,"integer witness disagrees")
        print("closest pair",ka,kb,"relative multiplier",u,"histogram",sorted(residuals.items()))
    return hit


def selftest():
    x=digits(5,1,(1<<1)|(1<<4))
    need(reality(x,2)==(1,1),"positive real control")
    pair(x,x,2)
    try:pair(x,(0,0,2,2,1),1)
    except ValueError:pass
    else:raise ValueError("bad pair accepted")
    for k in (1,2,13,26):
        q=tuple(19 if i%k==0 else 17 for i in range(26))
        need(qinfo(q)==(1,k),"wrong period")
    need(qinfo((17,)*26)==(0,1),"zero-energy period")
    print("word and energy controls passed")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="*",type=Path)
    p.add_argument("--proper",action="store_true")
    p.add_argument("--closest",action="store_true",help="also compare all distinct profile orbits quadratically")
    p.add_argument("--selftest",action="store_true")
    a=p.parse_args()
    if a.selftest:selftest()
    if a.files:verify_catalog(a.files,a.proper,a.closest)
    if not a.selftest and not a.files:p.error("supply catalog files or --selftest")
