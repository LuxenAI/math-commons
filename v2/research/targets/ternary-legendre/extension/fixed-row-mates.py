"""Check fixed asymmetric rows, their complementary ideals, and the mask search receipts."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from math import comb, gcd, prod, isqrt
from pathlib import Path
import json
from runpy import run_path

HERE = Path(__file__).resolve().parent
ANCHOR = "00121110211122022200101020221201010021022201120121120"
CONTROL = "01012212002122101"
CONTROL_MATE = "00210221111220120"
CONTROL11 = "00202111221"
ROWS = {11:CONTROL11,17:CONTROL,53:ANCHOR}


count_bits = getattr(int, "bit_count", lambda value: bin(value).count("1"))


def need(test, message):
    if not test:
        raise ArithmeticError(message)


@lru_cache(None)
def core():
    return run_path(str(HERE/"ternary-lift.py"))


@lru_cache(None)
def projections():
    return run_path(str(HERE/"three-changes53.py"))


def grid():
    from flint import acb, arb, ctx
    ctx.prec=128
    for j in range(159):
        w=acb(0,2*arb.pi()*j/159).exp()*10_000_000
        vals=[]
        for v in (w.real,w.imag):
            n=round(float(v))
            need(abs(v-n)<arb(1)/2,"ambiguous Fourier-grid rounding")
            vals.append(n)
        print(*vals)


def ceiling(s):
    from flint import acb, arb, ctx
    ctx.prec=128
    p=len(s)
    roots=[acb(0,2*arb.pi()*i/(3*p)).exp() for i in range(3*p)]
    energies=[abs(sum(roots[(3*k*j+p*int(d))%(3*p)] for j,d in enumerate(s)))**2
              for k in range(1,p)]
    need(all(0<v and v<2*(p+1) for v in energies),"physical spectral ceiling")


@lru_cache(None)
def split_tables():
    return run_path(str(HERE/"three-norm-supplement.py"))["split"](53)


def complement_norm(s):
    # The ceiling bounds each positive embedding of T=(108-|X|^2)/3 by 36.
    p=len(s)
    need(p==53,"period")
    moduli,bound=split_tables()
    n=0; m=1
    for q,z in moduli:
        v=1
        for k in range(1,p):
            f=sum(z[(3*k*j+p*int(d))%(3*p)] for j,d in enumerate(s))
            g=sum(z[(-3*k*j-p*int(d))%(3*p)] for j,d in enumerate(s))
            v=v*((108-f*g)*pow(3,-1,q))%q
        n+=m*((v-n)*pow(m,-1,q)%q);m*=q
    need(m>2*bound and 0<n<=36**52,"CRT and spectral bound")
    return n


def eisen_generator(q):
    from flint import fmpz
    r=int(fmpz(q-3).sqrtmod(q))
    a,b=q,min(r,q-r)
    while b*b>q:
        a,b=b,a%b
    w=isqrt((q-b*b)//3)
    need(b*b+3*w*w==q,"Eisenstein representation")
    return b+w,2*w


def eisenstein_residues(factors,m):
    lib=projections()
    residues={lib["power"]((0,-1),j,m) for j in range(6)}
    for q,e in factors:
        if q%3==2:
            need(e%2==0,"inert prime")
            v=pow(q,e//2,m)
            residues={(v*a%m,v*b%m) for a,b in residues}
        else:
            a,b=eisen_generator(q)
            for _ in range(e):
                residues={lib["multiply"](u,v,m) for u in residues for v in ((a,b),(a-b,-b))}
    return residues


def evaluate_component(s,q):
    p=len(s)
    def primitive(order):
        for g in range(2,q):
            u=pow(g,(q-1)//order,q)
            if u!=1:
                need(pow(u,order,q)==1,"root order")
                return u
        raise ArithmeticError("missing root")
    omega=primitive(3)
    z=primitive(p)
    powers=[pow(z,i,q) for i in range(p)]
    digits=(1,omega,omega*omega%q)
    zero=[]
    for k in range(1,p):
        f=sum(digits[int(d)]*powers[k*j%p] for j,d in enumerate(s))%q
        g=sum(digits[-int(d)%3]*powers[-k*j%p] for j,d in enumerate(s))%q
        if (2*(p+1)-f*g)%q==0:
            zero.append(k)
    need(len(zero)==1,"unique real prime over a simple split factor")
    k=zero[0]
    gauss=sum((1 if pow(j,(p-1)//2,p)==1 else -1)*powers[k*j%p] for j in range(1,p))%q
    root=(2*omega+1)*gauss%q
    need(root*root%q==(-3*p)%q,"quadratic Gauss embedding")
    a,b=eisen_generator(q)
    if (a+b*omega)%q:
        a,b=a-b,-b
    need((a+b*omega)%q==0,"Eisenstein orientation")
    return root,(a,b)


def joint(s,factors):
    from flint import fmpz_poly
    lib=projections()
    signed=[0 if d=="0" else 1 if d=="1" else -1 for d in s]
    required=int(fmpz_poly([1]*53).resultant(fmpz_poly(signed)))%3
    m=1
    states=[(1,0,0)]
    for q,e in factors:
        need(q%159==1 and e==1,"simple split ideal branch")
        r,(u,v)=evaluate_component(s,q)
        out=[]
        for a,b,z in states:
            for t,gen in ((r,(u,v)),(-r,(u-v,-v))):
                c,d=lib["multiply"]((a,b),gen,159)
                zz=z+m*((t-z)*pow(m,-1,q)%q)
                out.append((c,d,zz))
        m*=q;states=out
    winners=[]
    for a,b,z in states:
        associates=[lib["multiply"]((a,b),lib["power"]((0,-1),i,159),159) for i in range(6)]
        eisen=any(c%53==0 and d%53==52 and (c+d)%3==required for c,d in associates)
        # Changing the sign of z conjugates this quadratic ideal; principality is unchanged.
        form=lib["reduced_form"](-159,m,z if z%2 else z+m)
        if eisen and form[0]==1:
            winners.append((a,b,z))
    return winners


def inspect_rows():
    from flint import fmpz
    records=json.loads((HERE/"fixed-row-mates-data.json").read_text())
    counts=Counter()
    hard=[];classes=set()
    for s,certificate in records.items():
        p=len(s)
        need(p==53 and tuple(s.count(i) for i in "012")==(17,18,18),"counts")
        zeros={i for i,d in enumerate(s) if d=="0"}
        need(all({(c-i)%p for i in zeros}!=zeros for c in range(p)),"asymmetric deficient set")
        lag=[]
        for j in range(1,27):
            c=Counter((int(s[(i+j)%p])-int(s[i]))%3 for i in range(p))
            lag.append((c[1]-c[2])//3)
        need(sum(v!=0 for v in lag)>1 and any(v%2 for v in lag),"multiple nonreal lags and odd winding")
        centroid=sum(zeros)*pow(17,-1,53)%53
        centered=s[centroid:]+s[:centroid]
        orbit={"".join(str(sign*int(centered[j*u%p])%3) for j in range(p))
               for sign in (1,-1) for u in range(1,p)}
        key=min(orbit)
        need(len(orbit)==104 and key not in classes,"affine and color orbits")
        classes.add(key)
        ceiling(s)
        n=complement_norm(s)
        need(gcd(n,159)==1,"ramified primes absent")
        if "bad_divisor" in certificate:
            d=int(certificate["bad_divisor"])
            need(d>1 and n%d==0 and gcd(d,n//d)==1 and d%159!=1,"bad unitary divisor")
            counts["unitary"]+=1
            continue
        factors=[(int(q),e) for q,e in certificate["primes"]]
        need(len(set(q for q,_ in factors))==len(factors) and
             all(e>0 and fmpz(q).is_prime() and q not in (3,53) for q,e in factors) and
             prod(q**e for q,e in factors)==n,"complete prime certificate")
        if (0,52) not in eisenstein_residues(factors,53):
            counts["Eisenstein"]+=1
        elif not joint(s,factors):
            counts["joint"]+=1
        else:
            hard.append(s)
    need(len(records)==66 and counts=={"unitary":47,"Eisenstein":13,"joint":5} and hard==[ANCHOR],
         "fixed-row norm exclusions")
    print("Fixed rows",len(records),"excluded",dict(counts),"remaining",hard[0])


def independent_moment_counts(s):
    # Dense subset DP by (size, centroid, second and fourth moment).
    import numpy as np
    p=len(s);h=(p+1)//3;k=h-1;w=2*h
    pos=[i for i,d in enumerate(s) if d=="0"]
    center=sum(pos)*pow(k,-1,p)%p
    x=[(-1 if s[(i+center)%p]=="2" else int(s[(i+center)%p])) for i in range(p)]
    def moment(t,v):return sum(c*pow(i,t,p) for i,c in enumerate(v))%p
    D=[v*v for v in x]
    x1,x2,x3=(moment(i,x) for i in range(1,4))
    d2,d4=moment(2,D),moment(4,D)
    e2=(x1*x1-d2)%p
    y3=(-x3-3*x1*(d2-e2)*pow(w,-1,p))%p
    c=(-x2*x2+4*x1*(x3-y3)*pow(3,-1,p)-w*d4-3*(d2*d2+e2*e2))%p
    need(comb(p,k)<2**63,"integer DP bound")
    dp=np.zeros((k+1,p,p,p),dtype=np.int64)
    dp[0,0,0,0]=1
    for j in range(p):
        shifts=(j,j*j%p,pow(j,4,p))
        for t in range(min(k,j+1),0,-1):
            dp[t]+=np.roll(dp[t-1],shifts,(0,1,2))
    hist=dp[k,0,-e2%p]
    squares={i*i%p for i in range(p)}
    return int(hist.sum()),sum(int(v) for j,v in enumerate(hist) if (c+w*j)%p in squares)


def literal_small(s):
    from itertools import combinations
    p=len(s);h=(p+1)//3; allbits=(1<<p)-1
    def directed(z,a,b,lag):
        def rot(v):return ((v<<lag)&allbits)|(v>>(p-lag))
        zz,aa,bb=map(rot,(z,a,b))
        equal=count_bits(z&zz)+count_bits(a&aa)+count_bits(b&bb)
        one=count_bits(a&zz)+count_bits(b&aa)+count_bits(z&bb)
        return equal,one
    x=tuple(sum(1<<i for i,d in enumerate(s) if d==str(c)) for c in range(3))
    target=[]
    for lag in range(1,p//2+1):
        e,o=directed(*x,lag)
        target.append((2*h-2-e,2*h-o))
    solutions=[];checked=0
    for z in combinations(range(p),h-1):
        if sum(z)%p:continue
        zero=sum(1<<j for j in z)
        free=[j for j in range(p) if not zero>>j&1]
        for a in combinations(free,h):
            one=sum(1<<j for j in a);two=allbits^zero^one
            checked+=1
            if all(directed(zero,one,two,lag)==goal for lag,goal in enumerate(target,1)):
                s="".join("0" if zero>>j&1 else "1" if one>>j&1 else "2" for j in range(p))
                solutions.append((zero,s))
    need(checked=={11:1050,17:336336}[p],"all centered balanced small words")
    return sorted(solutions)


def split_squares(s,masks,q):
    """Independent direct summation at every nonzero exponent, including inverse exponents."""
    p=len(s);h=(p+1)//3
    need(q>2 and (q-1)%p==0 and all(q%d for d in range(2,isqrt(q)+1)),"split prime")
    z=next(t for i in range(2,q) if (t:=pow(i,(q-1)//p,q))!=1)
    need(pow(z,p,q)==1,"order p")
    powers=[[pow(z,k*j%p,q) for j in range(p)] for k in range(p)]
    x=[0 if d=="0" else 1 if d=="1" else -1 for d in s]
    X=[sum(xj*r for xj,r in zip(x,row))%q for row in powers]
    D=[sum(xj*xj*r for xj,r in zip(x,row))%q for row in powers]
    skew=[(D[k]*X[-k]-X[k]*D[-k])%q for k in range(p)]
    real=[(8*h-X[k]*X[-k]-3*D[k]*D[-k])%q for k in range(p)]
    squares={j*j%q for j in range(q)}
    accepted=set()
    for b in masks:
        sites=[j for j in range(p) if b>>j&1]
        E=[-sum(row[j] for j in sites)%q for row in powers]
        for k in range(1,p):
            n=E[k]*E[-k]%q
            if (skew[k]**2+4*n*(real[k]-3*n))%q not in squares:
                break
        else:accepted.add(b)
    return accepted


def check_search(path,p,complete,custom=None):
    s=custom or ROWS[p];k=(p+1)//3-1;half=p//2
    rows={};masks={};c=core();x=c["digits"](s)
    lines=Path(path).read_text().splitlines()
    if custom:
        need(lines[:1]==[f"first_row {p} {s}"],"custom receipt identity")
        lines=lines[1:]
    for line in lines:
        f=line.split()
        if f[:1]==["mask"]:
            _,j,b=f;j=int(j);b=int(b)
            need(j not in rows and 0<=j<=k and 0<=b<1<<p and count_bits(b)==k and
                 count_bits(b&((1<<half)-1))==j and b not in masks,"mask identity")
            z=[i for i in range(p) if b>>i&1]
            need(sum(z)%p==0 and c["admissible_moments"](x,z) is not None,"mask moments")
            masks[b]=j
        else:
            need(f[::2]==["split","half_products","moments2","moments4","square_all","xor"],"receipt format")
            j,full,a,b,n,h=map(int,f[1::2]);need(j not in rows and 0<=j<=k,"split")
            emitted=[v for v,i in masks.items() if i==j];checksum=0
            for v in emitted:checksum^=v
            need(full==comb(half,j)*comb(p-half,k-j) and full>=a>=b>=n==len(emitted)
                 and h==checksum,"split coverage")
            rows[j]=(full,a,b,n)
    need(all(i in rows for i in masks.values()),"orphan mask")
    if complete:need(set(rows)==set(range(k+1)),"missing split")
    sums=[sum(row[i] for row in rows.values()) for i in range(4)]
    if complete:
        need(sums[0]==comb(p,k),"all deficient sets")
    first,second={11:(23,67),17:(103,137),53:(107,743)}[p]
    need(split_squares(s,masks,first)==set(masks),"direct verification at the first split prime")
    survivors=split_squares(s,masks,second)
    hits=[];signed=0
    for b in masks:
        z=[i for i in range(p) if b>>i&1]
        for y in c["orientations"](x,z):
            signed+=1
            if c["profiles"](x,y)[1]:hits.append((b,c["raw"](y)))
    need(all(b in survivors for b,_ in hits),"second-prime consistency")
    if complete and s==ANCHOR:
        from hashlib import sha256
        canonical="\n".join(map(str,sorted(masks))).encode("ascii")
        need(sums==[32308782859535,11501880633,5859441312,178],"full scan counts")
        need(sha256(canonical).hexdigest()=="7fe397da29c62547a9c532a06d53f5e7ed46a13a6c3ca5122b6ea8c591facab8",
             "complete set of prime-107 masks")
        need(not survivors and not signed,"two independent terminal exclusions")
    if complete and s in (CONTROL11,CONTROL):
        need(sorted(hits)==literal_small(s),"all genuine small mates")
        known="02201121012" if p==11 else CONTROL_MATE
        need(any(y==c["raw"](c["centered"](c["digits"](known))) for _,y in hits),"positive control")
    print("checked",p,"splits",list(rows),"totals",sums,"second-prime masks",len(survivors),"signed orientations",signed,"full mates",hits)
    return {"first_prime_masks":len(masks),"second_prime_masks":len(survivors),
            "signed_orientations":signed,"mates":sorted(hits)}


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--grid",action="store_true")
    ap.add_argument("--moments",action="store_true")
    ap.add_argument("--neighborhood",metavar="FILE")
    ap.add_argument("--receipt",metavar="FILE")
    ap.add_argument("--row",metavar="WORD")
    ap.add_argument("--period",type=int,default=53,choices=(11,17,53))
    ap.add_argument("--partial",action="store_true")
    args=ap.parse_args()
    if args.moments:
        print("independent mask totals",independent_moment_counts(args.row or ROWS[args.period]))
    elif args.grid:
        grid()
    elif args.neighborhood:
        got=Path(args.neighborhood).read_text().splitlines()
        expected=sorted(json.loads((HERE/"fixed-row-mates-data.json").read_text()))
        need(got==expected,"neighborhood membership or multiplicity")
        print("exact neighborhood",len(got))
    elif args.receipt:
        check_search(args.receipt,args.period,not args.partial,args.row)
    else:
        inspect_rows()
