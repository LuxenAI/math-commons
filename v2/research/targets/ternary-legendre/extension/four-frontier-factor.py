"""Verify newly split four-edit norms and the deductions made from them."""
from argparse import ArgumentParser
from collections import Counter
from math import gcd,prod,isqrt
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
prior=runpy.run_path(str(HERE/"four-frontier-norm.py"))
quartic=runpy.run_path(str(HERE/"four-frontier-quartic.py"))
require=prior["need"]


def verify(p,rows,old):
    from flint import fmpz
    residual={(s,k):prod(int(q)**e for q,e in factors) for s,k,factors in old[str(p)]["partial"]}
    seen=set()
    counts=Counter()
    for shape,phase,kind,payload in rows:
        label=(shape,phase)
        require(label in residual and label not in seen,"overlapping or nonresidual template")
        seen.add(label)
        counts[kind]+=1
        sites=prior["short"]["positions"](shape)
        exponents=tuple(map(int,phase))
        n=prior["crt_norm"](p,sites,exponents)
        if kind=="unitary":
            u=int(payload)
            require(1<u<=n and n%u==0 and gcd(u,n//u)==gcd(u,3*p)==1 and u%(3*p)!=1,
                    "invalid unitary divisor")
        elif kind=="partial":
            remaining=n//residual[label]
            require(n%residual[label]==0,"old factor product does not divide norm")
            ff={int(q):(e,z) for q,e,z in payload}
            require(len(ff)==len(payload) and all(q>=2 and type(e) is int and e>0 and z in ("prime","composite")
                    and bool(fmpz(q).is_prime())==(z=="prime") for q,(e,z) in ff.items()),"invalid partial factors")
            require(prod(q**e for q,(e,z) in ff.items())==remaining and sum(e for e,z in ff.values())>1
                    and any(z=="composite" for e,z in ff.values()),"partial product or compositeness mismatch")
        else:
            fs={int(q):e for q,e in payload}
            require(len(fs)==len(payload) and all(type(e) is int and e>0 and fmpz(q).is_prime()
                    for q,e in fs.items()) and prod(q**e for q,e in fs.items())==n,"invalid full factors")
            classes=(("eisenstein",prior["angular"]),("eisenstein_degrees",prior["refined_angular"]),
                     ("quadratic_residues",prior["oriented_quadratic"]),("coupled",prior["joint_angular"]))
            actual="complete_pass"
            for name,rule in classes:
                if not rule(p,sites,exponents,fs):
                    actual=name
                    break
            if actual=="complete_pass" and not quartic["examine"](p,shape,phase,fs)[-1]:
                actual="quartic"
            require(kind==actual,"wrong result for new factorization")
    return dict(sorted(counts.items()))


def prime_sieve(n):
    a = bytearray(b'\x01') * (n + 1)
    a[:2] = b'\x00\x00'
    for i in range(2, isqrt(n) + 1):
        if a[i]:
            a[i * i:n + 1:i] = b'\x00' * ((n - i * i) // i + 1)
    return [i for i in range(2, n + 1) if a[i]]

def exponent(B):
    from flint import fmpz
    t = []
    for q in prime_sieve(B):
        z = q
        while z * q <= B:
            z *= q
        t.append(z)
    return fmpz(prod(t))

def gcd_chain(z, n):
    out = []
    for a in z:
        d = gcd(int(a), n)
        if 1 < d < n:
            out.append(d)
    return out

def torus_factors(n, p, Q, B2, step, base=3):
    """Find exact divisors with two stages in the norm-one Eisenstein group."""
    from flint import fmpz, fmpz_mod_poly_ctx
    ctx = fmpz_mod_poly_ctx(n)
    z = ctx.gen()
    norm = base * base - base + 1
    g = gcd(n, norm)
    if g != 1:
        return [g] if g != n else []
    alpha = ctx([base, 1])
    v = alpha * alpha * pow(norm, -1, n)
    w = v.pow_mod(Q * 6 * p, z * z + z + 1)
    (a, b) = (int(w[0]), int(w[1]))
    trace = (2 * a - b) % n
    g = gcd(n, trace - 2)
    found = [g] if 1 < g < n else []
    if g == n or not B2:
        return found
    baby = []
    (x, y) = (2, trace)
    for j in range(1, step + 1):
        if 2 * j < step and gcd(j, step) == 1:
            baby.append(y)
        (x, y) = (y, (trace * y - x) % n)
    xstep = x
    (x, y) = (2, xstep)
    giants = []
    for i in range(1, B2 // step + 2):
        giants.append(y)
        (x, y) = (y, (xstep * y - x) % n)
    polys = [z - a for a in baby]
    while len(polys) > 1:
        polys = [a * b for (a, b) in zip(polys[::2], polys[1::2])] + (polys[-1:] if len(polys) % 2 else [])
    vals = polys[0].multipoint_evaluate(giants)
    total = fmpz(1)
    for a in vals:
        total = total * int(a) % n
    d = gcd(int(total), n)
    if d > 1:
        if d < n:
            found.append(d)
        if d == n or d % (3 * p) == 1:
            seen = {}
            for (i, val) in enumerate(vals):
                g1 = gcd(int(val), d)
                if g1 > 1 and g1 not in seen:
                    seen[g1] = True
                    if g1 < n:
                        found.append(g1)
                    found.extend(gcd_chain((giants[i] - v for v in baby), g1))
    return sorted(set(found))

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--probe",nargs=2,metavar=("SHAPE","PHASES"),help="try a bounded torus factor search on one original composite")
    parser.add_argument("--B1",type=int,default=4000)
    parser.add_argument("--B2",type=int,default=1000000)
    args=parser.parse_args()
    new=json.loads((HERE/"four-frontier-factor.json").read_text())
    old=json.loads((HERE/"four-frontier-norm.json").read_text())
    if args.probe:
        if args.p is None:parser.error("--probe requires one length")
        if args.B1<2 or args.B2<0:parser.error("invalid smoothness bound")
        p=args.p
        shape,phase=args.probe
        original={(s,k):fs for s,k,fs in old[str(p)]["partial"]}
        require((shape,phase) in original,"unknown original composite-cofactor template")
        n=prior["crt_norm"](p,prior["short"]["positions"](shape),tuple(map(int,phase)))
        c=n//prod(int(q)**e for q,e in original[shape,phase])
        splits=torus_factors(c,p,exponent(args.B1),args.B2,2310)
        require(all(1<d<c and c%d==0 for d in splits),"invalid torus factor")
        print(p,shape,phase,splits)
        raise SystemExit(0)
    for p in ([args.p] if args.p else (53,59)):
        counts=verify(p,new[str(p)],old)
        print(p,counts,flush=True)
