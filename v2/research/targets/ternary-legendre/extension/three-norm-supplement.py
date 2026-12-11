"""Replay additional norm obstructions for the 33 mixed distance-three templates."""
from argparse import ArgumentParser
from functools import lru_cache
from importlib.util import spec_from_file_location,module_from_spec
from math import gcd,isqrt,prod
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent


def need(x,msg):
    if not x: raise ArithmeticError(msg)


def base():
    spec=spec_from_file_location("three_changes",HERE/"three-changes53.py")
    mod=module_from_spec(spec);spec.loader.exec_module(mod)
    return mod


@lru_cache(None)
def split(p):
    k=3*p
    x=1_500_000_000//k
    limit=(4*(p+1)//3)**(p-1)
    m=1;out=[]
    while m<=2*limit:
        x+=1;q=k*x+1
        if q%2==0 or any(q%i==0 for i in range(3,isqrt(q)+1,2)):continue
        g=2
        while True:
            w=pow(g,(q-1)//k,q)
            if pow(w,p,q)!=1 and pow(w,3,q)!=1:break
            g+=1
        need(pow(w,k,q)==1, "primitive root")
        out.append((q,[pow(w,i,q) for i in range(k)]));m*=q
    return out,limit


def field_norm(p,key):
    t,a,b=key;n,m=0,1
    tables,bound=split(p)
    for q,w in tables:
        value=1
        for k in range(1,p):
            i=(3*k+p*a)%(3*p);j=(3*k*t+p*b)%(3*p)
            z=1+(-1)**(a%2)*w[i]+(-1)**(b%2)*w[j]
            zstar=1+(-1)**(a%2)*w[-i]+(-1)**(b%2)*w[-j]
            value=(value*(4*(p+1)//3-(z%q)*(zstar%q)))%q
        n+=m*((value-n)*pow(m,-1,q)%q);m*=q
    if n*2>m:n-=m
    need(abs(n)<=bound,"norm outside integral bound")
    return n


def project(p,key,factors,kind,b):
    from flint import fmpz
    const=6*p
    qs=[x*x-x*y+y*y for x,y in factors]
    n=field_norm(p,key)
    need(len(set(qs))==len(qs) and prod(qs)==n and all(q%3==1 and fmpz(q).is_prime() for q in qs),
         "incomplete projected prime certificate")
    if kind=="eisenstein":
        s={b.power((0,-1),i,const) for i in range(6)}
        for a,d in factors:
            s={b.multiply(x,v,const) for x in s for v in ((a,d),(a-d,-d))}
        return not any(b.projection_passes(x,y,p,key) for x,y in s)
    if kind=="quadratic":
        return all(a>1 for a,bb,cc in b.projected_forms(p,key,qs))
    raise ValueError(kind)


def baseline(p,b):
    keys=b.templates(p);local=b.check(p,keys,b.WITNESS_PRIMES[p])
    out={k for k in keys if k not in local and (k[1]%3 or k[2]%3)
                         and not b.reciprocal(p,k) and k not in b.PROJECTED_PRIMES[p]}
    if p==53:out.remove((5,3,1))
    need(len(out)=={53:11,59:22}[p],"baseline changed")
    return out


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--projected",action="store_true",help="also verify any deposited split-prime projections (python-flint)")
    args=ap.parse_args()
    data=json.loads((HERE/"three-norm-supplement.json").read_text());b=base()
    for p in (53,59):
        survivors=baseline(p,b);rows=data[str(p)]
        methods={"unitary":0,"eisenstein":0,"quadratic":0}
        for r in rows:
            key=tuple(r["key"]);need(key in survivors,"duplicate or unknown template")
            n=field_norm(p,key)
            if r["method"]=="unitary":
                u=int(r["divisor"])
                need(n>0 and gcd(n,3*p)==1 and 1<u<=n and n%u==0 and gcd(u,n//u)==1 and u%(3*p)!=1,"divisor is not an obstruction")
            elif not args.projected:
                continue
            else:
                need(project(p,key,[(int(x),int(y)) for x,y in r["factors"]],r["method"],b),"surviving projected factor")
            methods[r["method"]]+=1;survivors.remove(key)
        print(p,"additional exclusions",methods,"remaining after selected tests",sorted(survivors))


if __name__=="__main__":main()
