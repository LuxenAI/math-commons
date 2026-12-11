"""Replay additional ideal and quadratic-field obstructions for four changes."""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
short=runpy.run_path(str(HERE/"four-progressions.py"))
three=runpy.run_path(str(HERE/"three-changes53.py"))
split=runpy.run_path(str(HERE/"three-norm-supplement.py"))["split"]
need=short["require"]
mul=three["multiply"]
power=three["power"]


@lru_cache(None)
def crt_norm(p,sites,e):
    """Independent CRT reconstruction in rational split primes, with the archimedean bound."""
    tables,bound=split(p)
    n,m=0,1
    for q,w in tables:
        value=1
        for k in range(1,p):
            exponents=[(3*k*s+p*j)%(3*p) for s,j in zip(sites,e)]
            z=sum((-1 if j%2 else 1)*w[i] for i,j in zip(exponents,e))
            bar=sum((-1 if j%2 else 1)*w[-i] for i,j in zip(exponents,e))
            value=value*(4*(p+1)//3-(z%q)*(bar%q))%q
        n+=m*((value-n)*pow(m,-1,q)%q)
        m*=q
    if 2*n>m:n-=m
    need(0<n<=bound,"invalid real norm")
    return n


@lru_cache(None)
def trace_basis(order):
    from flint import fmpz_poly as P
    phi=P.cyclotomic(order);d=phi.degree()//2;u=P([0,1]);t=[P([2]),u]
    for k in range(2,order//2+1):t.append(u*t[-1]-t[-2])
    f=P([phi[d]])+sum(phi[d+j]*t[j] for j in range(1,d+1))
    return f,[v%f for v in t]


def resultant_norm(p,sites,e,at_three=False):
    from flint import fmpz_poly as P
    order=p if at_three else 3*p
    f,traces=trace_basis(order)
    h=P([4*(p+1)//3-4])
    for i in range(4):
        for j in range(i):
            a=e[i]-e[j]
            t=(sites[i]-sites[j] if at_three else 3*(sites[i]-sites[j])+p*a)%order
            h-=(-1 if a%2 else 1)*traces[min(t,order-t)]
    return int(f.resultant(h))


def projection_targets(p,sites,key):
    h=(p+1)//3
    x,y=zip(*(short["ARROWS"][i] for i in key))
    units=[power((0,1),i,p) for i in range(3)]
    mod_p=set()
    for u in range(3):
        c=[h-int(i==u)-x.count(i) for i in range(3)]
        sizes=[c[i]+y.count(i) for i in range(3)]
        if min(c)<0 or sorted(sizes)!=[h-1,h,h]:continue
        v=sizes.index(h-1)
        numerator=tuple(-a-b for a,b in zip(units[u],units[v]))
        v1=mul(numerator,power((1,-1),p*p-2,p),p)
        mod_p.add(power(v1,p-1,p))
    d=[0]*(sites[-1]+1)
    for j,e in zip(sites,key):d[j]=e%3+1
    mod_two=three["field4_resultant"]([1]*p,d)
    return mod_p,mod_two,resultant_norm(p,sites,key,True)%3


@lru_cache(None)
def eisenstein_generator(q):
    """A generator of norm q for an already-proved prime q=1 mod 3."""
    from flint import fmpz
    root=int(fmpz(q-3).sqrtmod(q))
    for v in (root,q-root):
        a=q
        while v*v>q:a,v=v,a%v
        b=isqrt((q-v*v)//3)
        if v*v+3*b*b==q:
            return v+b,2*b
    raise ArithmeticError("no generator of the stated norm")


def angular(p,sites,key,factors):
    """Return True when at least one candidate passes all three residues."""
    pp,two,three_target=projection_targets(p,sites,key)
    m=6*p
    states={power((0,-1),k,m) for k in range(6)}
    for q,e in sorted(factors.items()):
        if q%3==2:
            if e%2:return False
            choices=[(pow(q,e//2,m),0)]
        elif q==3:
            choices=[power((1,-1),e,m)]
        else:
            a,b=eisenstein_generator(q)
            need(a*a-a*b+b*b==q,"bad split generator")
            choices=[mul(power((a,b),i,m),power((a-b,-b),e-i,m),m) for i in range(e+1)]
        states={mul(x,y,m) for x in states for y in choices}
    return any((a%p,b%p) in pp and a%2+2*(b%2)==two and (a+b)%3==three_target for a,b in states)


def refined_angular(p,sites,key,factors,allowed=None):
    """Eisenstein projection with residue degrees and the common-color indicator norm budget."""
    pp,two,three_target=projection_targets(p,sites,key)
    m=6*p;h=(p+1)//3
    common=len({e%3 for e in key})==1
    bound=(h*(p-h))**((p-1)//2)//(p-1)**((p-1)//2)
    states={power((0,-1),j,m):1 for j in range(6)}
    for q,e in sorted(factors.items()):
        order=1 if q==p else next(k for k in range(1,p) if pow(q,k,p)==1)
        if q%3==2:
            if e%2:return False
            compulsory=q**(e//2) if common and q not in (2,p) and order%2 else 1
            choices=[((pow(q,e//2,m),0),compulsory)]
        elif q==3:
            choices=[(power((1,-1),e,m),1)]
        else:
            a,b=eisenstein_generator(q)
            need(a*a-a*b+b*b==q,"bad split generator")
            choices=[]
            for j in range(0,e+1,order):
                if (e-j)%order or (allowed is not None and q in allowed and j not in allowed[q]):continue
                term=mul(power((a,b),j,m),power((a-b,-b),e-j,m),m)
                forced=q if common and q%(3*p)==1 and e==2 and j==1 else 1
                choices.append((term,forced))
        next_states={}
        for x,cost in states.items():
            for z,part in choices:
                cost2=cost*part
                if cost2>bound:continue
                at=mul(x,z,m)
                if at not in next_states or cost2<next_states[at]:next_states[at]=cost2
        states=next_states
    return any((a%p,b%p) in pp and a%2+2*(b%2)==two and (a+b)%3==three_target for a,b in states)


def quadratic(p,factors):
    """Return True if the odd norm is represented, or when the even case is outside this test."""
    from flint import fmpz
    if 2 in factors:return True
    disc=-3*p if p%4==1 else -p
    qs=sorted(factors)
    for exps in product(*(range(factors[q]%2,factors[q]+1,2) for q in qs)):
        roots={0};modulus=1
        for q,e in zip(qs,exps):
            if not e:continue
            qe=q**e
            if disc%q==0:
                if e>1:roots=set();break
                choices=[0]
            elif pow(disc%q,(q-1)//2,q)!=1:
                roots=set();break
            else:
                r=int(fmpz(disc%q).sqrtmod(q))
                mod=q
                while mod<qe:
                    r+=mod*((disc-r*r)//mod*pow(2*r,-1,q)%q);mod*=q
                need((r*r-disc)%qe==0,"bad quadratic root lift")
                choices=[r,-r]
            roots={b+modulus*((r-b)*pow(modulus,-1,qe)%qe) for b in roots for r in choices}
            modulus*=qe
        for b in roots:
            a,_,_=three["reduced_form"](disc,modulus,b if b%2 else b+modulus)
            if a==1:return True
    return False


def primitive_vectors(p,factors):
    """Enumerate all quadratic integers of the prescribed norm via primitive form reduction."""
    from flint import fmpz
    disc=-3*p if p%4==1 else -p
    qs=sorted(factors)
    total=prod(q**e for q,e in factors.items())
    for exps in product(*(range(factors[q]%2,factors[q]+1,2) for q in qs)):
        ex=dict(zip(qs,exps))
        n=prod(q**e for q,e in ex.items())
        content=isqrt(total//n)
        need(content*content*n==total,"wrong quadratic content")
        e=ex.get(2,0)
        twos={0};two=1
        for j in range(e+2):
            twos={s for r in twos for s in (r,r+two) if (s*s-disc)%(2*two)==0}
            two*=2
        modulus=two//2
        roots={r%modulus for r in twos}
        for q in qs:
            e=ex[q]
            if not e or q==2:continue
            qe=q**e
            if disc%q==0:
                if e>1:roots=set();break
                choices=[0]
            elif pow(disc%q,(q-1)//2,q)!=1:
                roots=set();break
            else:
                r=int(fmpz(disc%q).sqrtmod(q));m=q
                while m<qe:
                    r+=m*((disc-r*r)//m*pow(2*r,-1,q)%q);m*=q
                choices=[r,-r]
            roots={b+modulus*((r-b)*pow(modulus,-1,qe)%qe) for b in roots for r in choices}
            modulus*=qe
        for b in roots:
            a=n;x,y=1,0
            while True:
                nxt=(b+a-1)%(2*a)-a+1
                x-=((nxt-b)//(2*a))*y
                b=nxt;c,r=divmod(b*b-disc,4*a)
                need(r==0,"invalid integral quadratic form")
                if a<=c:break
                a,b=c,-b;x,y=y,-x
            if a!=1:continue
            need(b==1,"wrong principal form")
            x*=content;y*=content
            need(x*x+x*y+(1-disc)//4*y*y==total,"incorrect represented norm")
            yield from {(x,y),(-x,-y),(x+y,-y),(-x-y,y)}


def binary_cyclic_product(a,b,p):
    c=0
    while b:
        j=(b&-b).bit_length()-1
        c^=a<<j;b&=b-1
    mask=(1<<p)-1
    c=(c&mask)^(c>>p)
    return c^mask if c&(1<<(p-1)) else c


@lru_cache(None)
def dyadic_rational(p,sites,key):
    a=b=0
    for j,v in zip(sites,key):
        digit=v%3+1
        if digit&1:a^=1<<j
        if digit&2:b^=1<<j
    c=binary_cyclic_product(a,a,p)^binary_cyclic_product(a,b,p)^binary_cyclic_product(b,b,p)
    answer=1
    for k in {j*j%p for j in range(1,p)}:
        d=0
        for i in range(p):
            if c&(1<<i):d^=1<<(i*k%p)
        answer=binary_cyclic_product(answer,d,p)
    return answer in (0,1)


def oriented_vectors(p,sites,key,factors):
    disc=-3*p if p%4==1 else -p
    residue=pow(3,(p-1)//2,p)
    at_three=resultant_norm(p,sites,key,True)%3 if p%4==1 else None
    two=dyadic_rational(p,sites,key) if disc%8==5 and p%4==3 else None
    for a,b in primitive_vectors(p,factors):
        if (2*a+b-2*residue)%p:continue
        if at_three is not None and (2*a+b-2*at_three)%3:continue
        if at_three is None and (a%3==2 or (a+b)%3==2):continue
        if two is not None and (b%2==0)!=two:continue
        yield a,b


def oriented_quadratic(p,sites,key,factors):
    return next(oriented_vectors(p,sites,key,factors),None) is not None


def ord_at(q,value,cap):
    if value==0:return cap+1
    k=0
    while value%q==0:k+=1;value//=q
    return k


@lru_cache(None)
def joint_places(p,sites,key,q,e):
    """Return the matching square-root label and the two total real valuations."""
    m=q**(e+1)
    a,b=eisenstein_generator(q)
    o0=(-a*pow(b,-1,q))%q
    z0=next(z for x in range(2,q) if (z:=pow(x,(q-1)//p,q))!=1)
    z,o=pow(z0,q**e,m),pow(o0,q**e,m)
    need(pow(z,p,m)==pow(o,3,m)==1 and z%q!=1 and o%q!=1,"bad split lifts")
    zeta=[pow(z,j,m) for j in range(p)]
    chars=[0]+[1 if pow(j,(p-1)//2,p)==1 else -1 for j in range(1,p)]
    gauss=sum(chars[j]*zeta[j] for j in range(1,p))%m
    disc=-3*p if p%4==1 else -p
    d=(gauss*(1+2*o) if p%4==1 else gauss)%m
    need((d*d-disc)%m==0,"quadratic Gauss labeling")
    weights=[0,0]
    for j in range(1,p):
        v=sum(pow(-o,k,m)*zeta[(j*s)%p] for s,k in zip(sites,key))
        bar=sum(pow(-o,-k,m)*zeta[(-j*s)%p] for s,k in zip(sites,key))
        h=(4*(p+1)//3-v*bar)%m
        weights[chars[j]<0]+=ord_at(q,h,e)
    need(sum(weights)==e,"split real valuation totals disagree with the norm")
    return m,d,*weights


def allowed_split_powers(r,s,given):
    return {x+y for x in range(r+1) for y in range(s+1) if x+s-y==given}


def joint_angular(p,sites,key,factors):
    info={q:joint_places(p,sites,key,q,e) for q,e in factors.items() if q%(3*p)==1}
    for a,b in oriented_vectors(p,sites,key,factors):
        restrictions={}
        for q,(m,d,r,s) in info.items():
            v=ord_at(q,(2*a+b*(1+d))%m,factors[q])
            if v>factors[q]:raise ArithmeticError("quadratic projection valuation exceeds norm")
            restrictions[q]=allowed_split_powers(r,s,v)
        if refined_angular(p,sites,key,factors,restrictions):return True
    return False


def verify_rows(p,records):
    from flint import fmpz
    labels=short["all_shapes"](p)
    seen=set();counter={}
    for r in records:
        shape,phase,kind=r[:3];key=tuple(map(int,phase));sites=short["positions"](shape)
        need(shape in labels and key in short["templates"](p,shape) and (shape,key) not in seen,
             "duplicate or unknown template")
        seen.add((shape,key))
        n=crt_norm(p,sites,key)
        if kind=="unitary":
            u=int(r[3])
            need(1<u<=n and n%u==0 and gcd(u,3*p)==1 and gcd(u,n//u)==1 and u%(3*p)!=1,"bad unitary divisor")
        else:
            fs={int(q):e for q,e in r[3]}
            need(len(fs)==len(r[3]) and all(e>0 and fmpz(q).is_prime() for q,e in fs.items())
                 and prod(q**e for q,e in fs.items())==n,"incomplete prime factorization")
            if kind=="eisenstein":
                need(not angular(p,sites,key,fs),"Eisenstein residue survives")
            elif kind=="eisenstein_degrees":
                need(not refined_angular(p,sites,key,fs),"allocation budget survives")
            elif kind=="quadratic":
                need(not quadratic(p,fs),"quadratic norm represented")
            elif kind=="quadratic_residues":
                need(not oriented_quadratic(p,sites,key,fs),"quadratic residue candidate survives")
            elif kind=="coupled":
                need(not joint_angular(p,sites,key,fs),"coupled allocation survives")
            else:raise ValueError("unknown obstruction")
        counter[kind]=counter.get(kind,0)+1
    return seen,counter


def verify_remaining(p,section,verified):
    from flint import fmpz
    labels=short["all_shapes"](p)
    for kind in ("complete_pass","partial"):
        for shape,phase,provided in section[kind]:
            e=tuple(map(int,phase));sites=short["positions"](shape)
            need(shape in labels and e in short["templates"](p,shape) and (shape,e) not in verified,"bad residual label")
            verified.add((shape,e));n=crt_norm(p,sites,e)
            fs={int(q):v for q,v in provided}
            need(len(fs)==len(provided) and all(v>0 and fmpz(q).is_prime() for q,v in fs.items()),"bad residual factors")
            cofactor,rem=divmod(n,prod(q**v for q,v in fs.items()))
            need(rem==0 and all(cofactor%q for q in fs),"residual valuation discrepancy")
            if kind=="partial":
                need(cofactor>1 and not fmpz(cofactor).is_prime(),"unreported complete factorization")
            else:
                need(cofactor==1 and joint_angular(p,sites,e,fs),"complete pass fails its own test")


def split_controls():
    for p in (5,11,53,59):
        q,z0,o0=short["split_places"](p,30000)[0]
        m=q*q;z=pow(z0,q,m);o=pow(o0,q,m)
        roots=[pow(z,j,m) for j in range(p)]
        chi=[0]+[1 if pow(j,(p-1)//2,p)==1 else -1 for j in range(1,p)]
        disc=-3*p if p%4==1 else -p
        def label(j,w):
            g=sum(chi[i]*roots[(i*j)%p] for i in range(1,p))
            return (g*(1+2*w) if p%4==1 else g)%m
        d=label(1,o)
        need(d*d%m==disc%m,"split control Gauss identity")
        for j0 in (next(j for j in range(1,p) if chi[j]==1),next(j for j in range(1,p) if chi[j]==-1)):
            for chosen in (o,pow(o,2,m)):
                # V=Z-zeta^j0 + a*(W-chosen) + q, viewed as an integer polynomial
                # with the chosen lifted integers as constant coefficients.
                for a in range(1,q):
                    values={(j,w):(roots[j]-roots[j0]+a*(w-chosen)+q)%m
                            for j in range(1,p) for w in (o,pow(o,2,m))}
                    if sum(v%q==0 for v in values.values())==1:break
                else:raise ArithmeticError("synthetic unit valuation unavailable")
                h=[ord_at(q,values[j,o]*values[-j%p,pow(o,2,m)]%m,1) for j in range(1,p)]
                plus=sum(v for j,v in enumerate(h,1) if chi[j]==1);minus=sum(h)-plus
                ve=ord_at(q,prod(v for (j,w),v in values.items() if w==o)%m,1)
                vl=ord_at(q,prod(v for (j,w),v in values.items() if label(j,w)==d)%m,1)
                need(plus+minus==1 and allowed_split_powers(plus,minus,vl)=={ve}
                     and ve not in allowed_split_powers(plus,minus,1-vl),"incorrect linked prime orientation")


def controls():
    split_controls()
    from flint import fmpz
    for p in (5,11,53,59):
        disc=-3*p if p%4==1 else -p
        if disc%4!=1:continue
        for n in range(1,700):
            fs=dict((int(q),int(e)) for q,e in fmpz(n).factor())
            direct=any((a:=isqrt(4*n+disc*b*b))**2==4*n+disc*b*b and (a-b)%2==0
                       for b in range(isqrt(4*n//(-disc))+1))
            if n%2:need(direct==quadratic(p,fs),"imprimitive norm-form control")
            observed=set(primitive_vectors(p,fs))
            expected=set()
            for b in range(-isqrt(4*n//(-disc)),isqrt(4*n//(-disc))+1):
                y=isqrt(4*n+disc*b*b)
                if y*y!=4*n+disc*b*b:continue
                for z in (y,-y):
                    if (z-b)%2==0:expected.add(((z-b)//2,b))
            need(observed==expected,"incorrect quadratic generator census")
    for pattern in short["SHAPES"]:
        for key in short["templates"](5,pattern):
            if not short["brute"](5,pattern,key)[1]:continue
            sites=short["positions"](pattern);n=crt_norm(5,sites,key)
            fs=dict((int(q),int(e)) for q,e in fmpz(n).factor())
            need(n==resultant_norm(5,sites,key) and angular(5,sites,key,fs) and refined_angular(5,sites,key,fs) and oriented_quadratic(5,sites,key,fs) and joint_angular(5,sites,key,fs),"genuine pair")
    print("exact CRT/resultant, genuine length-5 projections and 2,796 complete quadratic generator sets and 16 split-prime orientation controls passed")


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--controls',action='store_true')
    ap.add_argument('--p',type=int,choices=(53,59))
    ap.add_argument('--sieve-binary',type=Path,help='also prove disjoint set coverage against the ten-million-prime-bound baseline')
    args=ap.parse_args()
    if args.controls:controls()
    ledger=json.loads((HERE/"four-frontier-norm.json").read_text())
    for p in ((args.p,) if args.p else (53,59)):
        section=ledger[str(p)]
        active,counts=verify_rows(p,section["records"])
        verify_remaining(p,section,active)
        counts.update(unfactored=len(section["partial"]),complete_pass=len(section["complete_pass"]))
        need(counts==section["counts"],"wrong disposition totals")
        if args.sieve_binary:
            baseline=json.loads((HERE/"four-progressions.json").read_text())[str(p)]
            inert,digest=short["global_sieve"](args.sieve_binary.resolve(),p,baseline["inert_cap"])
            universe={(s,e) for s in short["all_shapes"](p) for e in short["templates"](p,s)}
            need(digest==baseline["inert_sha256"] and not(active & inert.keys()) and active|inert.keys()==universe,
                 "global norm results do not partition all balanced templates")
        print(p,counts,flush=True)
