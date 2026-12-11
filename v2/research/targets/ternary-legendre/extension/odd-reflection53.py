"""Replay the three- and four-split exclusions for two odd windings at 53."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import comb, gcd, isqrt, prod
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
RING=(1<<53)-1
PINS={"odd-two53.py":"e82bd57df72e63a7bb879d63bec8494db69941404f8764e0e35452ebeed8e1b3",
      "jacobi53.py":"86e815e1524e5586ed838718ea5edf26345347e7fde13808953f7b4f69156fc2"}
def load(file):
    path=HERE/file
    if sha256(path.read_bytes()).hexdigest()!=PINS[file]:
        raise ValueError("changed source: "+file)
    spec=spec_from_file_location("reflection_"+file.split(".")[0],path)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base=load("odd-two53.py")
jac=load("jacobi53.py")
pop=base.pop


def assignments(r):
    groups={17:[],18:[]}
    for js in combinations(range(1,27),r):
        split=sum((1<<i)|(1<<(53-i)) for i in js)
        # Adding J fixes augmentation, leaving every primitive value unchanged.
        inv=base.inverse(split^RING,53)
        assert inv
        for t in range(2,27):
            inverse_t=pow(t,-1,53)
            if t>min(inverse_t,53-inverse_t):continue
            a0=base.rotate(inv,1)^base.rotate(inv,52)^base.rotate(inv,t)^base.rotate(inv,53-t)
            for w in (17,18):
                if w==17 and r%2:continue
                a=a0^(RING if w==17 else 0)
                if pop(a)==w and not a&split:groups[w].append((a,split,t))
    return groups


def canonical(prof):
    return min(tuple(prof[s*u%53] for s in range(1,27)) for u in range(1,53))


def run_branch(binary,w,r,inputs,exact,previous=False):
    data="".join(f"{a} {split} {t}\n" for a,split,t in inputs)
    cmd=[binary,"--near",str(w)] if previous else [binary,str(w),str(r)]
    run=subprocess.run(cmd,input=data,capture_output=True,text=True,check=True)
    fields=run.stderr.strip().split()
    if previous:
        assert fields[:3]==["near","weight",str(w)]
        fields=fields[3:]
    counts=dict(zip(fields[::2],map(int,fields[1::2])))
    balanced=len(inputs)*(1<<r)*comb(26-w//2-r,(18-r-r%2)//2)
    assert counts["anchors"]==len(inputs) and counts["balanced"]==balanced
    if not previous:assert counts["orientation_representatives"]*2==balanced
    all_rows=run.stdout.splitlines()
    assert len(all_rows)==counts["PSD_candidates"]
    rows=set();allowed=set(inputs);profiles={};outside=set()
    for row in all_rows:
        tag,es,fs,one,ts=row.split();e,f,t=int(es),int(fs),int(ts)
        assert tag=="word" and one=="1" and (e,f,t) not in rows
        rows.add((e,f,t))
        a,b=(f,RING^e^f) if w==18 else (e,f)
        split=b^sum(1<<(-j%53) for j in range(53) if b>>j&1)
        assert (a,split,t) in allowed
        if not previous:
            j=next(j for j in range(1,27) if split>>j&1)
            assert b>>j&1
        prof=base.profile(base.digits(53,e,f))
        assert base.odd_support(prof)==(1,t)
        key=canonical(prof)
        if exact.psd(e,f):
            profiles.setdefault(key,(e,f))
        else:
            outside.add(key)
    assert profiles.keys().isdisjoint(outside)
    print("anchor",w,"splits",r,"assignments",len(inputs),"balanced",balanced,
          "bounded rows",len(rows),"exact profiles",len(profiles),"outside profiles",len(outside))
    return profiles


class Certificate:
    def __init__(self,body):
        assert body["format"]=="odd-reflection-53-v1"
        self.cases=body["cases"]
        self.primes=body["prime_proofs"]
        self.generators=body["eisenstein_generators"]
        self.vectors=body["jacobi_vectors"]
        self.used=set()
        self.used_generators=set()
        self.used_vectors=set()
        self.used_proofs=set()

    @lru_cache(maxsize=None)
    def prime(self,p):
        if p<100000:return p>=2 and all(p%v for v in range(2,isqrt(p)+1))
        self.used_proofs.add(str(p))
        partial=self.primes[str(p)]
        assert len({q for q,_,_ in partial})==len(partial)
        known=1
        for q,v,a in partial:
            assert 2<=q<p and v>=1 and self.prime(q)
            assert (p-1)%(q**v)==0 and pow(a,p-1,p)==1
            assert gcd(pow(a,(p-1)//q,p)-1,p)==1
            known*=q**v
        assert (p-1)%known==0 and known**2>p
        return True

    def residues(self,factors):
        candidates={(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)}
        for p,m in factors:
            if p%3==1:
                self.used_generators.add(str(p))
                v=tuple(self.generators[str(p)])
                assert base.e_norm(v)==p
                pair=(v,base.conjugate(v))
            elif p==3:
                pair=((1,-1),)
            else:
                assert m%2==0
                pair=((p,0),);m//=2
            for _ in range(m):
                candidates={base.multiply(a,b) for a in candidates for b in pair}
        return {(a%53,b%53) for a,b in candidates}

    @lru_cache(maxsize=None)
    def character(self,q):
        self.used_vectors.add(str(q))
        v=self.vectors[str(q)]
        assert self.prime(q) and q%53==1 and q!=jac.ELL
        z=next(pow(t,(q-1)//53,q) for t in range(2,q) if pow(t,(q-1)//53,q)!=1)
        assert pow(z,53,q)==1
        assert len(v)==53 and sum(v)==0 and sum(a*a for a in v)==2*q
        corr=[sum(v[i]*v[(i+j)%53] for i in range(53)) for j in range(1,27)]
        assert sorted(corr)==[-q]+[0]*25
        assert all(jac.evaluate(v,pow(z,j,q),q)==0 for j in range(1,27))
        return z,jac.functional(v)

    def phase(self,factors,e,f):
        # beta=(36-|F-omega E|²) times its coefficient conjugate.
        a=[];b=[]
        for s in range(53):
            es,fs=base.rotate(e,s),base.rotate(f,s)
            ef=pop(e&fs);fe=pop(f&es)
            a.append(36*(s==0)-pop(e&es)-pop(f&fs)-fe)
            b.append(ef-fe)
        beta=[sum(a[i]*a[(s-i)%53]-a[i]*b[(s-i)%53]+b[i]*b[(s-i)%53] for i in range(53))
              for s in range(53)]
        assert all(beta[s]==beta[-s] for s in range(53))
        weights=[]
        for q,v in factors:
            if q%53==52:
                assert v%2==0
                continue
            assert q%53==1 and v==1
            z,c=self.character(q)
            choices=[i for i in range(1,27) if jac.evaluate(beta,pow(z,i,q),q)==0]
            assert len(choices)==1
            weights.append(jac.CHI[choices[0]]*c%jac.MOD)
        sums={sum(x*y for x,y in zip(weights,signs))%jac.MOD for signs in product((-1,1),repeat=len(weights))}
        assert 0 not in sums
        return weights

    def reject(self,e,f):
        n=base.complement_norm(e,f)
        assert n>0 and str(n) in self.cases
        self.used.add(str(n))
        item=self.cases[str(n)]
        assert len(item)==1
        method,value=next(iter(item.items()))
        if method=="coprime":
            g=value
            assert g>1 and g%3==2 and n%g==0 and gcd(g,n//g)==1
        else:
            assert method in ("residue","character")
            assert len({p for p,v in value})==len(value) and all(self.prime(p) and v>0 for p,v in value)
            assert prod(p**v for p,v in value)==n
            if method=="residue":
                assert (52,0) not in self.residues(value)
            else:
                weights=self.phase(value,e,f)
                print("impossible signed character residues",e,f,"weights",weights)
        return method

    def finish(self):
        assert self.used==self.cases.keys()
        assert self.used_generators==self.generators.keys() and self.used_vectors==self.vectors.keys()
        assert self.used_proofs==self.primes.keys()


def main():
    if not __debug__:raise RuntimeError("run with assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("--previous",help="optional old solver for full overlap on one and two splits")
    args=parser.parse_args()
    exact=base.certificate()
    if args.previous:
        for r in (1,2):
            for w,inputs in assignments(r).items():
                if not inputs:continue
                new=run_branch(args.binary,w,r,inputs,exact)
                old=run_branch(args.previous,w,r,inputs,exact,previous=True)
                assert new.keys()==old.keys()
        print("signed PSD profile sets agree with both previous split classes")
    cert=Certificate(json.loads((HERE/"odd-reflection53.json").read_text()))
    jac.controls()
    totals=Counter()
    for r in (3,4):
        for w,inputs in assignments(r).items():
            if not inputs:continue
            profiles=run_branch(args.binary,w,r,inputs,exact)
            tallies=Counter(cert.reject(e,f) for e,f in profiles.values())
            expected={(18,3):{"coprime":25,"residue":3},
                      (17,4):{"coprime":42,"residue":7,"character":2},
                      (18,4):{"coprime":35,"residue":5,"character":1}}
            assert tallies==expected[w,r]
            print("arbitrary-mate exclusions",w,r,dict(tallies))
            totals.update(tallies)
    cert.finish()
    print("verified",sum(totals.values()),"profile obstructions",dict(totals))


if __name__=="__main__":
    main()
