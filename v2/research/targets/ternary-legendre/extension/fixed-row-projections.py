"""Necessary quadratic and biquadratic norms for an arbitrary fixed first row."""
from functools import lru_cache
from math import prod
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
quart = runpy.run_path(str(HERE/"four-frontier-quartic.py"))
lib = quart["nlib"]
need = lib["need"]


def normalize(p, anchor, deficient):
    return "".join("2" if anchor>>j&1 else "0" if deficient>>j&1 else "1" for j in range(p))


def mask_counts(s):
    p = len(s)
    h = (p+1)//3
    need(p%6==5 and tuple(s.count(d) for d in "012")==(h-1,h,h), "word composition")
    return p,h


@lru_cache(None)
def rational_norm(s):
    from flint import fmpz_poly as P
    p,h = mask_counts(s)
    f,t = lib["trace_basis"](3*p)
    numerator = P([p+2])
    for k in range(1,(p+1)//2):
        counts = [0,0,0]
        for i in range(p):
            counts[(int(s[(i+k)%p])-int(s[i]))%3] += 1
        for d,c in enumerate(counts):
            j = (3*k+p*d)%(3*p)
            numerator -= c*t[min(j,3*p-j)]
    need(all(int(c)%3==0 for c in numerator), "nonintegral real polynomial")
    return int(f.resultant(numerator//3))


@lru_cache(None)
def relative_and_three(s):
    p,h = mask_counts(s)
    half = (p-1)//2
    squares = {j*j%p for j in range(1,p)}
    lim = 2*max(2*h,(p*p-2*(p+1)+2)//3)**half
    U = V = 0
    m = 1
    for q,table in lib["split"](p)[0]:
        r = [1,1]
        gauss = sum((1 if j in squares else -1)*table[3*j] for j in range(1,p))%q
        for k in range(1,p):
            powers = [(3*k*i+p*int(d))%(3*p) for i,d in enumerate(s)]
            z = sum(table[j] for j in powers)%q
            rev = sum(table[-j] for j in powers)%q
            b = int(k not in squares)
            r[b] = r[b]*((2*(p+1)-z*rev)*pow(3,-1,q)%q)%q
        root = gauss if p%4==1 else (1+2*table[p])*gauss%q
        D = p if p%4==1 else 3*p
        need(root*root%q==D%q, "Gauss sum orientation")
        u = (r[0]+r[1])%q
        v = (r[0]-r[1])*pow(root,-1,q)%q
        U += m*((u-U)*pow(m,-1,q)%q)
        V += m*((v-V)*pow(m,-1,q)%q)
        m *= q
        if m>2*lim:
            break
    need(m>2*lim, "quadratic CRT coverage")
    U = U-m if U*2>m else U
    V = V-m if V*2>m else V
    need(U*U-D*V*V == 4*rational_norm(s), "relative norm mismatch")
    from flint import fmpz_poly as P
    f,t = lib["trace_basis"](p)
    x = [0 if d=="0" else 1 if d=="1" else -1 for d in s]
    b = P([2*h-sum(i*i for i in x)])
    for k in range(1,half+1):
        b -= sum(i*x[(j+k)%p] for j,i in enumerate(x))*t[k]
    return (U,V),int(f.resultant(b))%3


def eisenstein(p, fs, at_three):
    ep,ewp = quart["ep"],quart["ewp"]
    states = {ewp((0,-1),j) for j in range(6)}
    for q,e in fs.items():
        if q==3:
            terms = [ewp((1,-1),e)]
        elif q%3==2:
            terms = [] if e%2 else [(q**(e//2),0)]
        else:
            a,b = lib["eisenstein_generator"](q)
            order = next(i for i in range(1,p) if pow(q,i,p)==1)
            terms = [ep(ewp((a,b),i),ewp((a-b,-b),e-i))
                     for i in range(0,e+1,order) if (e-i)%order==0]
        states = {ep(v,z) for v in states for z in terms}
    return sorted((2*a-b,b) for a,b in states
                  if a%p==0 and b%p==p-1 and (a+b)%3==at_three)


def quadratic_candidates(p,fs,at_three):
    residue = pow(3,(p-1)//2,p)
    out = set()
    for a,b in lib["primitive_vectors"](p,fs):
        if (2*a+b-2*residue)%p:
            continue
        if p%4==1 and (2*a+b-2*at_three)%3:
            continue
        if p%4==3 and (a%3==2 or (a+b)%3==2):
            continue
        out.add((2*a+b,b))
    return sorted(out)


def root_mod(order,q):
    for x in range(2,q):
        z = pow(x,(q-1)//order,q)
        if z!=1:
            need(pow(z,order,q)==1, "wrong split-prime root")
            return z
    raise ArithmeticError("missing nontrivial root")


def locations(s,q):
    p = len(s)
    w,z = root_mod(3,q),root_mod(p,q)
    zz = [pow(z,j,q) for j in range(p)]
    vals = (1,w,w*w%q)
    digits = list(map(int,s))
    zeros = []
    for k in range(1,p):
        a = sum(vals[d]*zz[k*j%p] for j,d in enumerate(digits))%q
        b = sum(vals[-d%3]*zz[-k*j%p] for j,d in enumerate(digits))%q
        if (2*(p+1)-a*b)%q==0:
            zeros.append(k)
    need(len(zeros)==1, "a simple split factor has a unique primitive zero with fixed cubic root")
    k = zeros[0]
    g = sum((1 if pow(j,(p-1)//2,p)==1 else -1)*zz[k*j%p] for j in range(1,p))%q
    eps = 1 if p%4==1 else -1
    need(g*g%q==eps*p%q, "quadratic Gauss sum")
    inv2 = pow(2,-1,q)
    return ((w,(1+g)*inv2%q),(w*w%q,(1+eps*g)*inv2%q))


def test(s,fs):
    from flint import fmpz
    p,h = mask_counts(s)
    n = rational_norm(s)
    need(n>0 and prod(q**e for q,e in fs.items())==n and
         all(e>0 and fmpz(q).is_prime() for q,e in fs.items()), "exact prime factorization")
    T,t = relative_and_three(s)
    M = eisenstein(p,fs,t)
    if not M:
        return "eisenstein"
    B = quadratic_candidates(p,fs,t)
    if not B:
        return "quadratic"
    lifts = {r for m in M for b in B for r in quart["gamma_lifts"](p,n,T,m,b)}
    if not lifts:
        return "biquadratic"
    ewp = lib["power"]
    target = ewp((2*h%p,h%p),(p-1)//2,p)
    inv2 = pow(2,-1,p)
    lifts = {g for g in lifts if ((g[0]+g[2]*inv2)%p,(g[1]+g[3]*inv2)%p)==target}
    if not lifts:
        return "conductor"
    for q,e in fs.items():
        if e!=1 or q%(3*p)!=1:
            continue
        places = locations(s,q)
        lifts = {(a,b,c,d) for a,b,c,d in lifts if
                 any((a+b*w+c*v+d*w*v)%q==0 for w,v in places)}
        if not lifts:
            return "split_ideals"
    return "open"


def controls():
    from flint import fmpz
    for s,y in (("00202111221","02201121012"),("01012212002122101","00210221111220120")):
        p,h = mask_counts(s)
        need(all([sum((int(q[(i+j)%p])-int(q[i]))%3==d for i in range(p) for q in (s,y))
                  for d in range(3)]==[2*h-2,2*h,2*h] for j in range(1,p)), "positive control pair")
        for x in (s,y):
            n = rational_norm(x)
            fs = {int(q):e for q,e in fmpz(n).factor()}
            need(test(x,fs)=="open", "rejected a genuine complementary row")
            print(p,x,"positive quadratic projections",n)


if __name__=="__main__":
    controls()
