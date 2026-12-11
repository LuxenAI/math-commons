"""Prepare a finite-field lifting test for physical phase words differing at fixed sites."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import isqrt
from pathlib import Path
import subprocess

# Each pair of bit planes represents 1, omega, omega^2 by 01,10,11.
MASKS = (
    (111820669440,46443646220763649), (158984209152,144117623523672064),
    (1657925847424,9906681036928), (283752267776,72128532416593920),
    (8594147606,306526327031212293), (9261375490,9148211789209642),
    (302786752,216181647195005840), (1099721408674,5630599484672042),
)
ROOTS = ((1,0),(0,1),(-1,-1))

def require(ok, why):
    if not ok:
        raise ValueError(why)

class Field:
    def __init__(self,p):
        require(p in (11,59),"supported periods are 11 and 59")
        self.p=p
        self.degree=p-1
        self.ones=(1<<p)-1
        self.squares={i*i%p for i in range(1,p)}
        self.omega=sum(1<<i for i in self.squares)
        exponent=self.degree//2
        require(pow(2,exponent,p)==p-1 and (1<<exponent)%3==2,"wrong involution")
        require(next(j for j in range(1,p) if pow(2,j,p)==1)==self.degree,"reducible binary cyclotomic polynomial")
        require(self.mul(self.omega,self.omega)==(self.omega^1),"wrong cubic root")
        self.order=(1<<exponent)+1
        factors=(3,11) if p==11 else (3,59,3033169)
        n=1
        for prime in factors:
            require(all(prime%i for i in range(2,isqrt(prime)+1)),"invalid group order")
            n*=prime
        require(n==self.order,"incorrect order factors")
        for u in range(2,200):
            generator=self.power(u,(1<<exponent)-1)
            if all(self.power(generator,self.order//q)!=1 for q in factors):
                require(self.power(generator,self.order)==1,"invalid norm group generator")
                break
        else:
            raise ValueError("generator not found")
        self.generator=generator
        self.powers=[1]
        for _ in range(self.degree):
            self.powers.append(self.mul(self.powers[-1],generator))
        transform=LinearMap(self.powers[:-1])
        self.feedback,remainder=transform.reduce(self.powers[-1])
        require(not transform.kernel and remainder==0,"generator does not span full field")

    def canonical(self,x):
        return x^self.ones if x>>self.degree else x

    def rotate(self,x,k):
        return ((x<<k)&self.ones)|(x>>(self.p-k))

    def mul(self,x,y):
        v=0
        while x:
            bit=x&-x
            v^=self.rotate(y,bit.bit_length()-1)
            x^=bit
        return self.canonical(v)

    def power(self,x,n):
        r=1
        while n:
            if n&1:r=self.mul(r,x)
            x=self.mul(x,x)
            n>>=1
        return r

    def permute(self,x,k):
        v=0
        while x:
            bit=x&-x
            v^=1<<((bit.bit_length()-1)*k%self.p)
            x^=bit
        return self.canonical(v)

    def dagger(self,x):
        return self.permute(x,-1)

    def evaluate(self,word,k):
        a,b=word
        return self.permute(a,k)^self.mul(self.omega,self.permute(b,k))

    def half_mask(self,digits):
        # The quadratic period theta solves theta^2+theta+(p+1)/4=0.
        # For p=11,59 the unique lift of omega to Z/4 is theta+2.
        values=[0]*self.p
        for j,color in enumerate(digits):
            if color<0:continue
            a,b=ROOTS[color]
            values[j]+=a+2*b
            for i in self.squares: values[(j+i)%self.p]+=b
        coeff=[(v-values[-1])%4 for v in values[:-1]]
        require(all(v%2==0 for v in coeff),"missing-root word does not vanish at the chosen primitive root")
        return sum((v//2)<<i for i,v in enumerate(coeff))

class LinearMap:
    def __init__(self,columns):
        self.pivots={}
        self.kernel=[]
        for i,v in enumerate(columns):
            index,remainder=self.reduce(v)
            index^=1<<i
            if remainder:self.pivots[remainder.bit_length()-1]=(remainder,index)
            else:self.kernel.append(index)

    def reduce(self,v):
        index=rest=0
        while v:
            j=v.bit_length()-1
            if j in self.pivots:
                pivot,expression=self.pivots[j]
                v^=pivot;index^=expression
            else:
                bit=1<<j
                rest^=bit;v^=bit
        return index,rest

def digits(planes,p):
    a,b=planes
    return [((a>>i)&1)+2*((b>>i)&1)-1 for i in range(p)]

def planes(colors):
    a=b=0
    for i,c in enumerate(colors):
        if c>=0:
            a|=((c+1)&1)<<i
            b|=(((c+1)>>1)&1)<<i
    return a,b

class Layout:
    def __init__(self,field,mask):
        self.f=field;self.mask=mask
        self.m=digits(mask,field.p)
        self.support=[i for i,c in enumerate(self.m) if c>=0]
        self.outside=[i for i,c in enumerate(self.m) if c<0]
        require(self.support and self.outside and field.evaluate(mask,1)==0,"mask needs one primitive zero")
        self.half=field.half_mask(self.m)
        self.other=field.evaluate(mask,2)
        require(self.other!=0,"mask vanishes at both primitive factors")
        self.columns=[]
        for j in self.outside:
            for c in (0,1):
                u=(1<<j,0) if c==0 else (0,1<<j)
                self.columns.append(field.evaluate(u,1) | (self.trace(field.evaluate(u,2))<<field.degree) |
                                    (1<<(2*field.degree+c)))
        self.system=LinearMap(self.columns)

    def trace(self,y):
        f=self.f
        t=f.mul(y,f.dagger(self.other))^f.mul(f.dagger(y),self.other)
        require(f.dagger(t)==t,"trace not fixed")
        return t

    def prepare(self,negatives,deficit):
        f=self.f
        require(0<=negatives<1<<len(self.support) and deficit in range(3),"invalid signs or deficit")
        x=[-1]*f.p;y=list(x);neg=list(x)
        for i,j in enumerate(self.support):
            c=self.m[j];n=(negatives>>i)&1
            x[j]=(c+1+n)%3;y[j]=(c+2-n)%3
            if n: neg[j]=c
        common=[(f.p+1)//3-int(i==deficit)-x.count(i) for i in range(3)]
        ny=[common[i]+y.count(i) for i in range(3)]
        require(min(common)>=0 and sorted(ny)==[(f.p+1)//3-1,(f.p+1)//3,(f.p+1)//3],"incompatible colors")
        a=planes(neg)
        norm_source=self.half^f.evaluate(a,1)
        principal=0
        for c,n in enumerate(common):
            if n&1:principal^=c+1
        offset=self.half | (self.trace(f.evaluate(a,2))<<f.degree) | (principal<<(2*f.degree))
        basis=f.powers[:-1]+[1<<i for i in range(f.p)]
        values=[self.system.reduce(v) for v in [offset]+[f.mul(norm_source,g) for g in basis]]
        # Compress the span of residuals into independent bits for the compiled replay.
        compressed=LinearMap([r for _,r in values])
        residual_basis=[r for r,e in compressed.pivots.values()]
        coordinates=LinearMap(residual_basis)
        def pack(v,r=0):
            low=high=0
            for i in range(len(self.outside)):
                low|=((v>>(2*i))&1)<<i
                high|=((v>>(2*i+1))&1)<<i
            bits,rest=coordinates.reduce(r)
            require(not rest and len(self.outside)+len(residual_basis)<=64,"oversized rank")
            return low|(bits<<len(self.outside)),high
        return {"f":f,"zero":int(norm_source==0),"degree":f.degree,"order":f.order,"feedback":f.feedback,
                "sx":planes(x),"sy":planes(y),"free":self.outside,"common":common,
                "table":[pack(v,r) for v,r in values[:1+f.degree]],
                "cyclic":[pack(v,r) for v,r in values[1+f.degree:]],
                "kernel":[pack(v) for v in self.system.kernel]}

def save_packet(data,path,cyclic=False):
    f=data["f"]
    lines=[f'{f.p} {data["zero"]} {data["degree"]} {data["order"]} {data["feedback"]}',
           ' '.join(map(str,(*data["sx"],*data["sy"]))),' '.join(map(str,data["common"])),
           ' '.join(map(str,[len(data["free"]),*data["free"]]))]
    lines.extend(' '.join(map(str,pair)) for pair in data["table"])
    lines.append(str(len(data["kernel"])))
    lines.extend(' '.join(map(str,pair)) for pair in data["kernel"])
    if cyclic:
        lines.append(str(f.dagger(f.generator)))
        lines.extend(' '.join(map(str,pair)) for pair in data['cyclic'])
    path.write_text('\n'.join(lines)+'\n')

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--index",type=int,choices=range(len(MASKS)))
    parser.add_argument("--signs",type=int)
    parser.add_argument("--deficit",type=int,choices=(0,1,2))
    parser.add_argument("--packet",type=Path)
    parser.add_argument("--cyclic",action="store_true",help="include the cyclic-coset data for the second enumerator")
    args=parser.parse_args()
    f=Field(59)
    if args.packet:
        require(None not in (args.index,args.signs,args.deficit),"select a mask, signs and deficient letter")
        data=Layout(f,MASKS[args.index]).prepare(args.signs,args.deficit)
        save_packet(data,args.packet,args.cyclic)
    else:
        for i,m in enumerate(MASKS):
            layout=Layout(f,m)
            print(i,'changes',len(layout.support),'binary unknowns',len(layout.columns),'rank',len(layout.system.pivots),
                  'maximum fillings for fixed signs, deficits and phase',1<<len(layout.system.kernel))
if __name__=="__main__":main()
