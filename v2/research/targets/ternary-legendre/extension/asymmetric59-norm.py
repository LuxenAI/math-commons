"""Calculate orientation and spectral norm data for the short asymmetric masks at 59."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import gcd,isqrt
from pathlib import Path
from argparse import ArgumentParser
import importlib.util
import json
import numpy as np

P=59
ORDER=3*P
POWER=4*(P+1)//3
SCALE=1<<24
ROOTS=((1,0),(0,1),(-1,-1))
HERE=Path(__file__).resolve().parent
MASKS=(
    (111820669440,46443646220763649),
    (158984209152,144117623523672064),
    (1657925847424,9906681036928),
    (283752267776,72128532416593920),
    (8594147606,306526327031212293),
    (9261375490,9148211789209642),
    (302786752,216181647195005840),
    (1099721408674,5630599484672042),
)
def require(condition,msg):
    if not condition: raise ValueError(msg)

def import_local(name):
    spec=importlib.util.spec_from_file_location(name,HERE/(name+".py"))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def support(a,b):
    positions=[i for i in range(P) if ((a|b)>>i)&1]
    colors=[(((a>>i)&1)+2*((b>>i)&1))-1 for i in positions]
    return positions,colors

def orientations(colors):
    width=len(colors)
    masks=np.arange(0,1<<width,2,dtype=np.int64)
    neg=((masks[:,None]>>np.arange(width,dtype=np.int64))&1)
    signs=1-2*neg
    x=(np.asarray(colors)[None,:]+1+neg)%3
    y=(np.asarray(colors)[None,:]+2-neg)%3
    nx=np.stack([(x==i).sum(1) for i in range(3)],axis=1)
    ny=np.stack([(y==i).sum(1) for i in range(3)],axis=1)
    valid=np.zeros(masks.size,dtype=bool)
    for deficient in range(3):
        goal=np.full(3,20);goal[deficient]=19
        free=goal-nx
        valid|=(np.min(free,axis=1)>=0)&np.all(np.sort(free+ny,axis=1)==[19,20,20],axis=1)
    return masks[valid],signs[valid]

@lru_cache(None)
def cos_grid():
    return import_local("reciprocal59-norm").certified_cos()

def power_witnesses(positions,colors,signs):
    width=len(positions)
    pairs=list(combinations(range(width),2))
    cross=np.column_stack([signs[:,i]*signs[:,j] for i,j in pairs])
    cs=cos_grid()
    trig=np.asarray([[cs[(P*(colors[i]-colors[j])+3*k*(positions[i]-positions[j]))%ORDER]
                      for k in range(1,P)] for i,j in pairs],dtype=np.int64)
    powers=width*SCALE + 2*(cross@trig)
    guard=len(pairs)
    high=powers>POWER*SCALE+guard
    unsure=(abs(powers-POWER*SCALE)<=guard)
    require(not np.any(unsure),"refine the rational trigonometric bounds")
    return np.where(np.any(high,axis=1),np.argmax(high,axis=1)+1,0)

def modular_roots(bound):
    modulus=1
    k=1_500_000_000//ORDER
    while modulus<=2*bound:
        k+=1
        prime=k*ORDER+1
        if prime%2==0 or any(prime%d==0 for d in range(3,isqrt(prime)+1,2)):continue
        base=2
        while True:
            generator=pow(base,(prime-1)//ORDER,prime)
            if generator and pow(generator,3,prime)!=1 and pow(generator,P,prime)!=1:break
            base+=1
        require(pow(generator,ORDER,prime)==1,"auxiliary root order")
        require(prime*prime < 1<<63,"product overflows int64")
        yield prime,[pow(generator,i,prime) for i in range(ORDER)]
        modulus*=prime

def integer_norms(positions,colors,signs):
    width=len(positions)
    bound=max(POWER,width*width-POWER)**(P-1)
    residues=[0]*len(signs)
    modulus=1
    for prime,roots in modular_roots(bound):
        exponents=np.asarray([[(P*c+3*k*j)%ORDER for k in range(1,P)] for j,c in zip(positions,colors)])
        omega=np.asarray(roots,dtype=np.int64)
        forward=(signs@omega[exponents])%prime
        reverse=(signs@omega[(-exponents)%ORDER])%prime
        values=(POWER-(forward*reverse)%prime)%prime
        products=np.ones(len(signs),dtype=np.int64)
        for column in values.T:
            products=(products*column)%prime
        inv=pow(modulus,-1,prime)
        residues=[n+modulus*((int(v)-n)*inv%prime) for n,v in zip(residues,products)]
        modulus*=prime
    require(modulus>2*bound,"incomplete CRT")
    values=[n-modulus if 2*n>modulus else n for n in residues]
    require(all(abs(n)<=bound for n in values),"CRT bound")
    return values

@lru_cache(None)
def trace_model():
    return import_local("three-changes53").trace_polynomials(ORDER)

def resultant_control(pos,colors,mask):
    from flint import fmpz_poly
    minimal,traces=trace_model()
    h=fmpz_poly([POWER-len(pos)])
    for i,j in combinations(range(len(pos)),2):
        e=(P*(colors[i]-colors[j])+3*(pos[i]-pos[j]))%ORDER
        sign=(-1 if ((mask>>i)^(mask>>j))&1 else 1)
        h-=sign*traces[min(e,ORDER-e)]
    return int(minimal.resultant(h%minimal))

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,help="write every orientation, spectral witness and signed norm")
    parser.add_argument("--frontier",type=Path,help="write the orientations surviving both verified tests")
    parser.add_argument("--receipt",type=Path,default=HERE/"asymmetric59-norm-receipt.json")
    parser.add_argument("--upto",type=int,choices=(15,16),default=16)
    parser.add_argument("--resultant-controls",action="store_true",help="compare selected CRT norms to exact polynomial resultants with python-flint")
    args=parser.parse_args()
    certificate=json.loads(args.receipt.read_text())
    require(certificate["version"]==1 and [r["planes"] for r in certificate["orbits"]]==[list(m) for m in MASKS],"mask catalog")
    data=[];frontier=[]
    for index,(a,b) in enumerate(MASKS):
        pos,colors=support(a,b)
        if len(pos)>args.upto:continue
        masks,signs=orientations(colors)
        witness=power_witnesses(pos,colors,signs)
        norms=integer_norms(pos,colors,signs)
        require(all(n>0 for n,k in zip(norms,witness) if not k),"positive powers gave nonpositive norm")
        if args.resultant_controls:
            for j in sorted({0,len(masks)//2,len(masks)-1,*[j for j,k in enumerate(witness) if k][:1]}):
                require(resultant_control(pos,colors,int(masks[j]))==norms[j],"independent resultant mismatch")
        rows=[[int(mask),int(k),str(n)] for mask,k,n in zip(masks,witness,norms)]
        data.append({"a":a,"b":b,"records":rows})
        receipt=certificate["orbits"][index]
        units={int(m):int(v) for m,v in receipt["units"]}
        require(len(units)==len(receipt["units"]),"duplicated divisor")
        seen=set();left=[]
        for mask,k,s in rows:
            if mask in units:
                n,u=int(s),units[mask]
                require(k==0 and n>0 and 1<u<=n and n%u==0 and gcd(u,n//u)==1 and gcd(u,ORDER)==1 and u%ORDER!=1,"invalid unramified norm divisor")
                seen.add(mask)
            elif not k:left.append(mask)
        counts=dict(orientations=len(rows),power=int(np.count_nonzero(witness)),coprime_divisor=len(units),remaining=len(left))
        require(seen==set(units) and counts==receipt["counts"],"incomplete or overlapping orientation proof")
        frontier.append({"index":index,"planes":[a,b],"signs":left})
        print(index,len(pos),counts,flush=True)
    if args.out:args.out.write_text(json.dumps(data,separators=(",",":"))+"\n")
    if args.frontier:args.frontier.write_text(json.dumps(frontier,separators=(",",":"))+"\n")
if __name__=="__main__":main()
