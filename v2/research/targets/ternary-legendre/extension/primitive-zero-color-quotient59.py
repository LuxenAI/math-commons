"""Check binary color-mask quotients of singular rows at 11 and the field arithmetic at 59."""
from collections import Counter
from itertools import combinations
from math import isqrt
from pathlib import Path
import runpy

BASE = runpy.run_path(str(Path(__file__).with_name("primitive-zero-colors59.py")))
mask, product, power = (BASE[n] for n in ("mask","convolution","field_power"))
fmul, affine, need = (BASE[n] for n in ("field_product","affine","need"))


def residue(m, p):
    # Reduce a p-site binary polynomial modulo Phi_p at the primitive root.
    return m ^ ((1<<p)-1) if m >> (p-1) else m


def quotient(b, a, p):
    # Both masks have odd weight. The primitive field value has a unique lift of augmentation 1.
    need(a.bit_count()%2 == b.bit_count()%2 == 1 and residue(a,p)!=0, "binary division")
    v=fmul(residue(b,p),power(residue(a,p),(1<<(p-1))-2,p),p)
    u=v if v.bit_count()%2 else v^((1<<p)-1)
    need(product(u,a,p)==b,"binary quotient")
    return u


def norm(m,p):
    return product(m,affine(m,-1,0,p),p)


def squares(p):
    return mask({j*j%p for j in range(1,p)})


def aligned_units(p,q):
    full=(1<<p)-1
    n=full^1^q
    need(product(q,q,p)==n and product(q,n,p)==1, "square mask order")
    return {affine(m,1,t,p) for m in (1,q,n) for t in range(p)}


def singular_row(a,p,q):
    # Label the deficient color 1, and align the same vanishing factor for every row.
    full=(1<<p)-1
    n=full^q^1
    row=(a,full^product(q,a,p),full^product(n,a,p))
    need(BASE["reconstruct"](a,p,q)==(a,min(row[1:]),max(row[1:])), "singular composition")
    u,v=residue(q,p),residue(n,p)
    need(BASE["evaluate"](row,(1,u,v),p)==0 and
         BASE["evaluate"](row,(1,v,u),p)==residue(a,p), "two primitive components")
    return row


def directed_profile(row,p):
    digits=[next(c for c,m in enumerate(row) if m>>j&1) for j in range(p)]
    return [[sum((digits[(i+j)%p]-digits[i])%3==d for i in range(p))
             for d in range(3)] for j in range(1,p)]


def control11():
    p=11
    q=squares(p)
    # Direct evaluation covers every balanced partition, including both majority labelings.
    one,u,v=BASE["alphabet"](p)
    found={}
    total=0
    for three in combinations(range(p),3):
        a=mask(three)
        for four in combinations([i for i in range(p) if not a>>i&1],4):
            b=mask(four)
            c=((1<<p)-1)^a^b
            if b>c:
                continue
            total+=1
            flags=[BASE["evaluate"]((a,b,c),letters,p)==0 for letters in ((one,u,v),(one,v,u))]
            if any(flags):
                need(sum(flags)==1 and a not in found,"factor or reconstruction ambiguity")
                row=singular_row(a,p,q)
                need(set(row)=={a,b,c},"literal census disagrees")
                found[a]=row
    need((total,len(found))==(5775,55),"period-11 census")
    need(len(aligned_units(p,q))==2**5+1==33,"alignment subgroup")
    qroot=residue(q,p)
    conjugate_letters=(1,fmul(qroot,qroot,p),qroot)
    field_norms={a:power(BASE["evaluate"](row,conjugate_letters,p),33,p)
                 for a,row in found.items()}
    profiles={a:directed_profile(row,p) for a,row in found.items()}
    binary_norms={a:norm(a,p) for a in found}
    need(sorted(Counter(binary_norms.values()).values())==[11]*5, "norm class sizes")
    candidates=exact=0
    for a,x in found.items():
        for b,y in found.items():
            joint=[[i+j for i,j in zip(c,d)] for c,d in zip(profiles[a],profiles[b])]
            literal=all(counts==[6,8,8] for counts in joint)
            equal=binary_norms[a]==binary_norms[b]
            need(equal==(field_norms[a]==field_norms[b]), "field and cyclic norm tests differ")
            need(not literal or equal,"exact candidate missed by norm")
            exact+=literal
            if equal:
                candidates+=1
                u=quotient(b,a,p)
                need(norm(u,p)==1 and u.bit_count()==1, "period-11 physical quotient not a shift")
                need(tuple(product(u,m,p) for m in x)==y,"color action")
    need((candidates,exact)==(605,0), "unexpected period-11 pair census")
    print("Period 11:",len(found),"singular partitions;",len(found)**2,"ordered comparisons;",
          candidates,"equal-norm ordered pairs (including 55 diagonal);",exact,"literal pairs")


def control59():
    p=59
    q=squares(p)
    group=aligned_units(p,q)
    large=3033169
    N=2**29+1
    need(N==3*p*large and all(large%d for d in range(2,isqrt(large)+1)), "norm-group factors")
    need(len(group)==177 and all(norm(u,p)==1 and power(residue(u,p),177,p)==1 for u in group),
         "alignment subgroup")
    a=570831255185130367
    row=singular_row(a,p,q)
    weights=Counter()
    for u in group:
        b=product(u,a,p)
        weights[b.bit_count()]+=1
        need(quotient(b,a,p)==u and norm(b,p)==norm(a,p),"aligned norm test")
        if b.bit_count()==19:
            need(u.bit_count()==1 and tuple(product(u,m,p) for m in row)==singular_row(b,p,q),
                 "shifted physical colors")
    need(weights=={19:59,39:118},"alignment weight distribution")
    # V/V* is unitary by construction. This example tests the large-prime branch in the ring.
    seed=mask((0,1,3))
    u=quotient(seed,affine(seed,-1,0,p),p)
    v=residue(u,p)
    need(norm(u,p)==1 and u not in group and power(v,N,p)==1
         and all(power(v,N//f,p)!=1 for f in (3,p,large)), "planted full order")
    b=product(u,a,p)
    need(norm(a,p)==norm(b,p) and b.bit_count()==31 and quotient(b,a,p)==u,
         "algebraic control unexpectedly physical")
    print("Period 59: 177 aligned units give",dict(sorted(weights.items())),"deficient-image weights")
    print("Planted binary unit",u,"has order",N,"and gives weight",b.bit_count(),"on the 19-site mask")


if __name__=="__main__":
    control11()
    control59()
