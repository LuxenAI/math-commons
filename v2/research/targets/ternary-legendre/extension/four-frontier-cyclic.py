"""Certify cyclic local quotients for the original cofactors of the four-edit frontier."""
from argparse import ArgumentParser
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


def check(p,which=()):
    old=json.loads((HERE/"four-frontier-norm.json").read_text())[str(p)]["partial"]
    factor_products={(s,k):prod(int(q)**e for q,e in fs) for s,k,fs in old}
    with TemporaryDirectory() as directory:
        path=Path(directory)/"live.json"
        cover["count"](p,path)
        live={(r["shape"],r["phase"]) for r in json.loads(path.read_text())["unresolved"]}
    if which:
        need(tuple(which) in live,"template is outside the current unresolved set")
        live={tuple(which)}
    for shape,phases in sorted(live):
        identity=(shape,phases)
        need(identity in factor_products,"an original cofactor is missing")
        sites=cover["base"]["positions"](shape)
        f,h=places["polynomials"](p,sites,tuple(map(int,phases)))
        n=int(f.resultant(h))
        c,r=divmod(n,factor_products[identity])
        need(r==0 and c>1 and gcd(c,3*p*factor_products[identity])==1,"invalid residual norm")
        g=monic_gcd(f,h,c)
        need(len(g)==2 and g[1]==1,"nonlinear gcd at "+str(identity))
        if which:
            root=(-g[0])%c
            need(int(f(root))%c==int(h(root))%c==0,"wrong common root")
            print("cofactor",c,"root",root)
    print(p,len(live),"cofactors with a monic linear gcd",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--template",nargs=2,metavar=("SUPPORT","PHASES"))
    parser.add_argument("--controls",action="store_true")
    args=parser.parse_args()
    if args.controls:
        # One common integral root, with consecutive distinct second roots.
        need(monic_gcd([12,-7,1],[15,-8,1],35)==[32,1],"common-root control")
        # A repeated rational norm distributed over different roots modulo five.
        try:monic_gcd([0,-1,1],[0,5],35)
        except ArithmeticError:pass
        else:raise ArithmeticError("nonunit division accepted")
    if args.template and not args.p:parser.error("--template requires one length")
    for p in ([args.p] if args.p else (53,59)):
        check(p,args.template or ())
