"""Certify cyclic local quotients for the original cofactors of the four-edit frontier."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import runpy

HERE=Path(__file__).resolve().parent
cover=runpy.run_path(str(HERE/"four-frontier-coverage.py"))
places=runpy.run_path(str(HERE/"four-frontier-places.py"))
need=cover["require"]


def trim(f):
    while f and f[-1]==0:
        f.pop()


def monic_gcd(a,b,modulus):
    """Every nonzero leading coefficient used for division must be a unit."""
    a=[int(x)%modulus for x in a]
    b=[int(x)%modulus for x in b]
    trim(a)
    trim(b)
    while b:
        lead=b[-1]
        divisor=gcd(lead,modulus)
        need(divisor==1,f"Euclidean division exposed a nonunit with gcd {divisor}")
        inv=pow(lead,-1,modulus)
        b=[(x*inv)%modulus for x in b]
        for i in range(len(a)-len(b),-1,-1):
            multiplier=a[i+len(b)-1]
            if multiplier:
                for j,x in enumerate(b):
                    a[i+j]=(a[i+j]-multiplier*x)%modulus
        trim(a)
        a,b=b,a
    return a


@lru_cache(maxsize=None)
def inert_degree(p,q):
    """Real residue degree at an inert K/F place, or zero when it splits."""
    from flint import fmpz
    need(bool(fmpz(q).is_prime()) and gcd(q,3*p)==1,"invalid known prime")
    power=1
    for exponent in range(1,p):
        power=power*q%(3*p)
        if power==1:
            return 0
        if power==3*p-1:
            return exponent
    raise ArithmeticError("incomplete multiplicative-order search")


def other_places(p,f,h,known):
    from flint import fmpz_mod_poly_ctx
    seen=set()
    inert=0
    for value,exponent in known:
        q=int(value)
        need(q not in seen and type(exponent) is int and exponent>0,"invalid prime multiplicity")
        seen.add(q)
        degree=inert_degree(p,q)
        need(q%3!=2 or exponent%2==0,"the known factor product is not an Eisenstein norm")
        if degree:
            ctx=fmpz_mod_poly_ctx(q)
            g=ctx(list(f)).gcd(ctx(list(h))).degree()
            need(g==degree and exponent%(2*degree)==0,"known inert local obstruction")
            inert+=1
    return inert


def lifted_control_353():
    """A separate residue-ring evaluation at every primitive 59th-root index."""
    p,q=59,353
    modulus=q**3
    short=cover["base"]
    mul=short["eisenstein_product"]
    power=short["eisenstein_power"]
    root=next(x for b in range(1,q) if (x:=power((1,b),(q*q-1)//p,q)) not in ((0,0),(1,0)))
    z=power(root,q**4,modulus)
    need(power(z,p,modulus)==(1,0) and (z[0]%q,z[1]%q)!=(1,0)
         and mul(z,(z[0]-z[1],-z[1]),modulus)==(1,0),"bad cubic-precision root")
    for shape,phase in (("0.4.5.13","0204"),("0.4.7.12","0315")):
        places=[]
        for j in range(1,p):
            a=b=0
            for index,e in zip(short["positions"](shape),map(int,phase)):
                x,y=mul(power(z,j*index,modulus),power((0,-1),e,modulus),modulus)
                a+=x
                b+=y
            h=(4*((p+1)//3)-(a*a-a*b+b*b))%modulus
            if h%q==0:
                places.append((j,h))
        need(len(places)==1 and places[0][1]%(q*q)==0 and places[0][1]!=0,"wrong individual q-adic valuation")
        print("353",shape,phase,places,flush=True)


def field_controls():
    """Fully factored field solutions, and a unitary-divisor counterexample."""
    from flint import fmpz
    baseline=json.loads((HERE/"four-frontier-norm.json").read_text())
    extra=json.loads((HERE/"four-frontier-factor.json").read_text())
    joins={(r["p"],r["shape"],r["phase"]) for r in json.loads((HERE/"four-frontier-join.json").read_text())["rows"]}
    cases=((53,"0.1.5.12","0203",True),(59,"0169","0143",True),(53,"0.1.10.13","0124",False))
    for p,shape,phase,positive in cases:
        old={(s,k):fs for s,k,fs in baseline[str(p)]["partial"]}
        fs=old[shape,phase]
        records={(s,k):(kind,payload) for s,k,kind,payload in extra[str(p)]}
        kind,payload=records[shape,phase]
        f,h=places["polynomials"](p,cover["base"]["positions"](shape),tuple(map(int,phase)))
        n=int(f.resultant(h))
        known=prod(int(q)**e for q,e in fs)
        c,rem=divmod(n,known)
        need(rem==0 and gcd(c,3*p*known)==1 and len(monic_gcd(f,h,c))==2,"bad field control cofactor")
        other_places(p,f,h,fs)
        if positive:
            need(kind=="complete_pass" and (p,shape,phase) in joins,"missing finite digit control")
            need(all(fmpz(q).is_prime() and (int(q)%3!=2 or e%2==0) for q,e in payload)
                 and prod(int(q)**e for q,e in payload)==n,"positive norm control")
        else:
            u=int(payload)
            need(kind=="unitary" and n%u==0 and gcd(u,n//u)==1 and u%3==2,"negative norm control")
    print("two field-norm examples excluded by finite digit joins; one negative field-norm example")


HISTORICAL={
    53:"1207c54cf19243e75a250a906334e2741423f094e2b0af9976cba034c163598f",
    59:"8b7be7b5304469cf2a6f65b49399deaf45a03c06593eee8a27ac488ab428255f",
}


def labels(p,export):
    data=json.loads(export.read_text())
    need(data["counts"]["p"]==p,"wrong historical prime")
    rows=[(r["shape"],r["phase"]) for r in data["unresolved"]]
    need(len(set(rows))==len(rows),"duplicate historical template")
    raw="".join(f"{s} {k}\n" for s,k in sorted(rows)).encode()
    need(sha256(raw).hexdigest()==HISTORICAL[p],"wrong historical template set")
    return set(rows)


def check(p,which=(),historical=None):
    old=json.loads((HERE/"four-frontier-norm.json").read_text())[str(p)]["partial"]
    factorizations={(s,k):fs for s,k,fs in old}
    if historical:
        live=labels(p,historical)
    else:
        with TemporaryDirectory() as directory:
            path=Path(directory)/"live.json"
            cover["count"](p,path)
            live={(r["shape"],r["phase"]) for r in json.loads(path.read_text())["unresolved"]}
    if which:
        need(tuple(which) in factorizations,"template has no original partial factorization")
        live={tuple(which)}
    known_inert=0
    for shape,phases in sorted(live):
        identity=(shape,phases)
        need(identity in factorizations,"an original cofactor is missing")
        sites=cover["base"]["positions"](shape)
        f,h=places["polynomials"](p,sites,tuple(map(int,phases)))
        n=int(f.resultant(h))
        fs=factorizations[identity]
        known=prod(int(q)**e for q,e in fs)
        c,r=divmod(n,known)
        need(r==0 and c>1 and gcd(c,3*p*known)==1,"invalid residual norm")
        known_inert+=other_places(p,f,h,fs)
        g=monic_gcd(f,h,c)
        need(len(g)==2 and g[1]==1,"nonlinear gcd at "+str(identity))
        if which:
            root=(-g[0])%c
            need(int(f(root))%c==int(h(root))%c==0,"wrong common root")
            print("cofactor",c,"root",root)
    print(p,len(live),"cofactors with a monic linear gcd;",known_inert,"known inert places, all even",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--template",nargs=2,metavar=("SUPPORT","PHASES"))
    parser.add_argument("--controls",action="store_true")
    parser.add_argument("--historical",type=Path,help="complete coverage export from the pinned parallelogram checkpoint")
    args=parser.parse_args()
    if args.controls:
        lifted_control_353()
        field_controls()
        need(inert_degree(53,317)==1 and inert_degree(53,2)==0,"Frobenius controls")
        # One common integral root, with consecutive distinct second roots.
        need(monic_gcd([12,-7,1],[15,-8,1],35)==[32,1],"common-root control")
        # A repeated rational norm distributed over different roots modulo five.
        try:monic_gcd([0,-1,1],[0,5],35)
        except ArithmeticError:pass
        else:raise ArithmeticError("nonunit division accepted")
    if (args.template or args.historical) and not args.p:parser.error("choose a prime for a named input")
    if args.template and args.historical:parser.error("choose the complete historical set or one template")
    for p in ([args.p] if args.p else (53,59)):
        check(p,args.template or (),args.historical)
