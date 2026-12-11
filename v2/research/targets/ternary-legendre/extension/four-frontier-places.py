"""Check individual inert-prime valuation witnesses at roots of the real cyclotomic polynomial."""
from math import gcd
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
norm=runpy.run_path(str(HERE/"four-frontier-norm.py"))
require=norm["need"]


def polynomials(p,sites,phases):
    order=3*p
    f,traces=norm["trace_basis"](order)
    h=4*(p+1)//3-4
    for i in range(4):
        for j in range(i):
            phase=phases[i]-phases[j]
            shift=(3*(sites[i]-sites[j])+p*phase)%order
            h-=(-1 if phase%2 else 1)*traces[min(shift,order-shift)]
    return f,h


def local(f,h,p,q,n):
    from flint import fmpz,fmpz_mod_poly_ctx
    require(fmpz(q).is_prime() and gcd(q,3*p)==1,"invalid unramified rational prime")
    require(any(pow(q,j,3*p)==3*p-1 for j in range(1,p)),"complex conjugation outside decomposition group")
    exponent=0
    while n%q==0:
        exponent+=1
        n//=q
    context=fmpz_mod_poly_ctx(q)
    ff=context(list(f))
    require(ff.gcd(ff.derivative()).degree()==0,"real polynomial ramified")
    degree=ff.gcd(context(list(h))).degree()
    return exponent,degree


def controls():
    from flint import fmpz_poly,fmpz_mod_poly_ctx
    z=fmpz_poly([0,1])
    for p,q in ((53,317),(59,353)):
        f,_=norm["trace_basis"](3*p)
        roots=fmpz_mod_poly_ctx(q)(list(f)).roots()
        good=[]
        for r,_ in roots:
            a=int(r)
            for t in (a,a+q):
                if int(f(t))%(q*q)!=0:
                    good.append(t)
                    break
            if len(good)==2:break
        require(len(good)==2,"two independent local places required")
        a,b=good
        square=(z-a)**2
        two_places=(z-a)*(z-b)
        require(local(f,square,p,q,abs(int(f.resultant(square))))==(2,1),"false rejection of actual square")
        require(local(f,two_places,p,q,abs(int(f.resultant(two_places))))==(2,2),"missed odd local valuations")
    print("two local squares accepted and two split-place obstructions detected")


if __name__=="__main__":
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--controls",action="store_true")
    args=parser.parse_args()
    if args.controls:controls()
    data=json.loads((HERE/"four-frontier-places.json").read_text())
    for p in (53,59):
        seen=set()
        for s,k,q,e,g in data[str(p)]:
            sites=norm["short"]["positions"](s)
            key=tuple(map(int,k))
            require(s in norm["short"]["all_shapes"](p) and key in norm["short"]["templates"](p,s)
                    and (s,k) not in seen,"invalid template")
            f,h=polynomials(p,sites,key)
            n=norm["crt_norm"](p,sites,key)
            require(local(f,h,p,q,n)==(e,g) and e<2*g,"invalid individual valuation witness")
            seen.add((s,k))
        print(p,len(seen),"verified individual-place exclusions")
