"""Direct controls for the two-reflected-color, two-odd-lag exclusion."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from math import comb, gcd, isqrt
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
PIN="686b484dd382d712308bb355ffe6a02fb5370e5bd4a2270f6d2a8452d5919574"
pop = getattr(int,"bit_count",lambda value:bin(value).count("1"))

def certificate():
    file=HERE/"even-windings53.py"
    assert sha256(file.read_bytes()).hexdigest()==PIN
    spec=spec_from_file_location("odd_two_exact_psd",file)
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def digits(p,e,f):
    g=((1<<p)-1)^e^f
    assert e>=0 and f>=0 and not e&f and (e|f)<1<<p
    w=tuple(0 if e>>i&1 else 1 if f>>i&1 else 2 for i in range(p))
    h=(p+1)//3
    assert [w.count(i) for i in range(3)]==[h-1,h,h]
    return w

def profile(w):
    p=len(w)
    out=[(p,0)]
    for s in range(1,p):
        diffs=[(w[(j+s)%p]-w[j])%3 for j in range(p)]
        d, rem=divmod(diffs.count(1)-diffs.count(2),3)
        assert rem==0
        out.append((diffs.count(0),d))
    return tuple(out)

def odd_support(prof):
    return tuple(s for s in range(1,len(prof)//2+1) if prof[s][1]%2)

def direct_pair(x,y):
    n=len(x);h=(n+1)//3
    for s in range(1,n):
        bins=Counter((w[(i+s)%n]-w[i])%3 for w in (x,y) for i in range(n))
        assert [bins[j] for j in range(3)]==[2*h-2,2*h,2*h]

def refl_masks(p, w, c):
    center=c*pow(2,-1,p)%p
    pairs=[(center+a)%p for a in range(1,p//2+1)]
    for choice in combinations(pairs,w//2):
        anchor=(w%2)<<center
        for a in choice:
            anchor|=1<<a|1<<((c-a)%p)
        yield anchor

def literal_small(p,w):
    ring=(1<<p)-1;h=(p+1)//3
    out=set()
    bs=list(refl_masks(p,h,1))
    for a in refl_masks(p,w,0):
        for b in bs:
            if a&b:continue
            e,f=(ring^a^b,a) if w==h else (a,b)
            s=odd_support(profile(digits(p,e,f)))
            if len(s)==2:out.add((e,f,*s))
    return out

def all_small(p):
    # All deficiency masks modulo affine transformations. Each F/G pair fixes
    # a zero at the first available position. Small residual stabilizers may
    # produce duplicates; report only distinct profile keys.
    h=(p+1)//3
    seen=set();by={}
    half=p//2
    for bits in combinations(range(p),h-1):
        mask=sum(1<<j for j in bits)
        if mask in seen:continue
        for u in range(1,p):
            for k in range(p):
                seen.add(sum(1<<((u*j+k)%p) for j in bits))
        sites=[j for j in range(p) if not(mask>>j&1)]
        for fbits in combinations(sites[1:],h):
            f=sum(1<<j for j in fbits)
            w=digits(p,mask,f)
            prof=profile(w)
            if len(odd_support(prof))!=2:continue
            key=min(tuple(prof[s*u%p] for s in range(1,half+1)) for u in range(1,p))
            by.setdefault(key,(w,prof))
    hits={}
    for key,(w,prof) in by.items():
        opp=min(tuple((2*h-2-prof[u*s%p][0],-prof[u*s%p][1]) for s in range(1,p//2+1)) for u in range(1,p))
        if opp not in by or key>opp:continue
        b,other=by[opp]
        u=next(u for u in range(1,p) if all((2*h-2-prof[s][0],-prof[s][1])==other[u*s%p] for s in range(1,p)))
        y=tuple(b[i*u%p] for i in range(p))
        direct_pair(w,y)
        hits[key]=["".join(map(str,z)) for z in (w,y)]
    return len(by),len(hits),next(iter(hits.values()),None)

def emitted(binary,p,w,show):
    run=subprocess.run([binary,str(p),str(w),"0",str(comb(p//2,w//2)),show],
                       capture_output=True,check=True,text=True)
    rows=set()
    for line in run.stdout.splitlines():
        tag,e,f,t,u=line.split()
        assert tag==("balanced" if show=="--balanced" else "word")
        record=tuple(map(int,(e,f,t,u)))
        assert record not in rows
        rows.add(record)
    line=run.stderr.splitlines()[0]
    fields=line.split()
    counters=dict(zip(fields[::2],map(int,fields[1::2])))
    assert (counters["p"],counters["weight"],counters["anchors"])==(p,w,comb(p//2,w//2))
    assert len(rows)==counters["balanced" if show=="--balanced" else "PSD_candidates"]
    if p==53:
        assert counters["trials"]==325*counters["anchors"] and counters["PSD_candidates"]==0
    print(line)
    return rows

def rotate(x,k,p=53):
    return ((x<<k)&((1<<p)-1)) | (x>>(p-k))


def inverse(x,p):
    u,v,s,t=x,(1<<p)|1,1,0
    while u!=1:
        if not u: return 0
        d=u.bit_length()-v.bit_length()
        if d<0: u,v,s,t,d=v,u,t,s,-d
        u^=v<<d
        s^=rotate(t,d%p,p)
    return s


def near_inputs():
    p=53
    ring=(1<<p)-1
    by={17:[],18:[]}
    counts=Counter()
    for r in (1,2):
        for js in combinations(range(1,27),r):
            split=sum((1<<i)|(1<<(p-i)) for i in js)
            inv=inverse(split^ring,p)
            assert inv
            for t in range(2,27):
                recip=pow(t,-1,p)
                if t>min(recip,p-recip): continue
                a0=rotate(inv,1)^rotate(inv,p-1)^rotate(inv,t)^rotate(inv,p-t)
                for w in (17,18):
                    a=a0^(ring if w%2 else 0)
                    if pop(a)!=w or a&split or w%2 and r%2: continue
                    by[w].append((a,split,t))
                    counts[w,r]+=2**r*comb(26-w//2-r,(18-r-r%2)//2)
    return by,counts


def complement_norm(e,f):
    # Primitive spectral power divided by 3 has the factor F-omega E.
    p=53
    w=digits(p,e,f)
    a,b=[],[]
    for s in range(p):
        def corr(i,j):
            return sum(w[(l+s)%p]==i and w[l]==j for l in range(p))
        a.append(36*(s==0)-corr(1,1)-corr(0,0)-corr(1,0))
        b.append(corr(0,1)-corr(1,0))
    beta=[sum(a[i]*a[(s-i)%p]-a[i]*b[(s-i)%p]+b[i]*b[(s-i)%p] for i in range(p)) for s in range(p)]
    assert all(beta[i]==beta[-i] for i in range(p))
    m=[[beta[(i-j)%p]+beta[(i+j)%p]-2*beta[j] for i in range(1,27)] for j in range(1,27)]
    sign,previous=1,1
    for k in range(25):
        pivot=next((i for i in range(k,26) if m[i][k]),None)
        if pivot is None:return 0
        if pivot!=k:m[k],m[pivot],sign=m[pivot],m[k],-sign
        h=m[k][k]
        for i in range(k+1,26):
            for j in range(k+1,26):
                m[i][j],r=divmod(m[i][j]*h-m[i][k]*m[k][j],previous)
                assert r==0
        previous=h
    return sign*m[-1][-1]


def multiply(x,y):
    a,b=x;c,d=y
    return (a*c-b*d,a*d+b*c-b*d)


def conjugate(x):
    a,b=x
    return a-b,-b


def e_norm(x):
    a,b=x
    return a*a-a*b+b*b


GENERATORS = {
    383112444859501585446230596287260937312825903617846639107:
        (-20480366047414012311436709517,-1961994829273993915849362299),
    57241:(-269,-80),
    617684411778187498055674030539734845808092546207103517757:
        (23720677892306048382256983717,-2128281143951818336096950551),
}

PRIME_PROOFS = {7367863458698759: [(2, 1, 7), (173, 1, 2), (277, 1, 2), (563, 1, 2), (11059, 1, 2)],
 1087659754410321537739084380944082350528893796413: [(2, 2, 2),
                                                     (3, 1, 2),
                                                     (293, 1, 2),
                                                     (53783, 1, 2),
                                                     (7367863458698759, 1, 2)],
 383112444859501585446230596287260937312825903617846639107: [(2, 1, 2),
                                                             (3, 1, 2),
                                                             (7, 1, 2),
                                                             (53, 1, 2),
                                                             (79, 1, 2),
                                                             (2003, 1, 2),
                                                             (1087659754410321537739084380944082350528893796413,
                                                              1,
                                                              2)],
 1341896909: [(2, 2, 2), (11, 1, 2), (37, 1, 2), (101, 1, 2)],
 123454515629: [(2, 2, 2), (23, 1, 2), (1341896909, 1, 2)],
 1187839: [(2, 1, 3), (3, 3, 2), (21997, 1, 2)],
 774872517583: [(2, 1, 3), (3, 2, 2), (36241, 1, 2), (1187839, 1, 2)],
 18397111350639608323021339714606598234002286285431: [(2, 1, 3),
                                                      (3, 1, 2),
                                                      (5, 1, 2),
                                                      (11, 1, 2),
                                                      (42391, 1, 2),
                                                      (123454515629, 1, 2),
                                                      (774872517583, 1, 2)],
 617684411778187498055674030539734845808092546207103517757: [(2, 2, 2),
                                                             (3, 2, 2),
                                                             (53, 1, 2),
                                                             (17597, 1, 2),
                                                             (18397111350639608323021339714606598234002286285431,
                                                              1,
                                                              2)]}


@lru_cache(maxsize=None)
def prime(p):
    if p<100000:
        return p>=2 and all(p%q for q in range(2,isqrt(p)+1))
    assert p in PRIME_PROOFS
    factors=PRIME_PROOFS[p]
    assert len({q for q,_,_ in factors})==len(factors)
    known=1
    for q,v,witness in factors:
        assert prime(q) and v>=1 and (p-1)%(q**v)==0
        assert pow(witness,p-1,p)==1 and gcd(pow(witness,(p-1)//q,p)-1,p)==1
        known*=q**v
    assert (p-1)%known==0 and known*known>p
    return True


def admissible_residues(n):
    units=[(1,0),(0,1),(-1,-1),(-1,0),(0,-1),(1,1)]
    reps=units
    left=n
    for p,v in GENERATORS.items():
        if left%p:continue
        assert prime(p) and e_norm(v)==p and p%3==1
        left//=p
        reps=[multiply(x,y) for x in reps for y in (v,conjugate(v))]
    assert left==1 and all(e_norm(v)==n for v in reps)
    return {(x%53,y%53) for x,y in reps}


def near(binary,exact):
    by,counts=near_inputs()
    assert counts=={(17,2):6023160,(18,1):437580,(18,2):3758040}
    representatives={}
    for w, inputs in by.items():
        data="".join(f"{a} {split} {t}\n" for a,split,t in inputs)
        record=subprocess.run([binary,"--near",str(w)],input=data,capture_output=True,check=True,text=True)
        print(record.stderr.strip())
        stats=record.stderr.split()
        assert int(stats[4])==len(inputs) and int(stats[6])==sum(v for (weight,_),v in counts.items() if weight==w)
        rows=record.stdout.splitlines()
        assert len(rows)==int(stats[8])
        allowed=set(inputs)
        for row in rows:
            tag,e,f,one,t=row.split();e,f,t=int(e),int(f),int(t)
            assert tag=="word" and one=="1"
            a,b=(f,((1<<53)-1)^e^f) if w==18 else (e,f)
            split=b^sum(1<<((-i)%53) for i in range(53) if b>>i&1)
            assert (a,split,t) in allowed
            prof=profile(digits(53,e,f))
            assert odd_support(prof)==(1,t)
            key=min(tuple(prof[u*s%53] for s in range(1,27)) for u in range(1,53))
            representatives.setdefault(key,(e,f))
    reasons=Counter()
    # Each g is 2 mod 3. A norm cannot have a coprime factor equal to g;
    # g need not itself be prime.
    witnesses=(317,953,14627,15263,676703,2357969,73446870317,9065018663,338037552059,12819918657569)
    for e,f in representatives.values():
        if not exact.psd(e,f):
            reasons["ceiling"]+=1
            continue
        n=complement_norm(e,f)
        assert n>0
        if any(n%g==0 and g%3==2 and gcd(g,n//g)==1 for g in witnesses):
            reasons["coprime factor"]+=1
        else:
            residues=admissible_residues(n)
            assert (52,0) not in residues
            reasons["residue modulo 53"]+=1
            print("failed resultant residue",n,"possible residues",len(residues))
    print("near-reflection exact profile classifications",dict(reasons))
    assert reasons=={"ceiling":1,"coprime factor":12,"residue modulo 53":2}




def mod4_control():
    w=tuple(map(int,"00202111221"))
    p=len(w)
    a=[int(t==0) for t in w]
    f0=[int(t==1) for t in w]
    sites=[j for j in range(p) if not a[j]][1:]
    directions=[]
    span={0}
    for k in range(1,1<<len(sites)):
        v=sum(1<<j for i,j in enumerate(sites) if k>>i&1)
        if v in span or pop(v)%2:continue
        if any(sum((a[(j-s)%p]-a[(j+s)%p])*(v>>j&1) for j in range(p))%2 for s in range(1,p//2+1)):
            continue
        directions.append(v)
        span|={v^x for x in span}
    tests=0
    for mask in range(1<<len(directions)):
        selected=[v for i,v in enumerate(directions) if mask>>i&1]
        digit=[]; lifts=[]
        for j in range(p):
            n=sum(v>>j&1 for v in selected)
            lifts.append((f0[j]+(1-2*f0[j])*n+2*comb(n,2))%4)
            digit.append(0 if a[j] else (1 if (f0[j]+n)%2 else 2))
        prof=profile(digit)
        assert odd_support(prof)==(1,3)
        for s in range(1,p//2+1):
            d=sum((a[(j-s)%p]-a[(j+s)%p])*lifts[j] for j in range(p))
            m=p-2*sum(a)+2*sum(a[j]*a[(j+s)%p] for j in range(p))
            m+=sum((a[(j-s)%p]+a[(j+s)%p]-2)*lifts[j] for j in range(p))
            m+=2*sum((lifts[j]%2)*(lifts[(j+s)%p]%2) for j in range(p))
            assert (m-prof[s][0])%4==(d-prof[s][1])%4==0
            tests+=1
    print("quadratic mod-four agreement/winding checks",tests)

def controls(binary,full):
    assert __debug__
    mod4_control()
    exact=certificate()
    source=(HERE/"odd-two53.cpp").read_text()
    constants={int(p):(int(x),int(y)) for p,x,y in re.findall(r'\{(\d+),\{(\d+),(\d+)\}\}',source)}
    assert len(constants)==4
    lo,hi=exact.pi_interval(42)
    for p,(x,y) in constants.items():
        lo_t,hi_t=2*lo/(3*p),2*hi/(3*p)
        for j,c in enumerate((x,y)):
            ll,hh=(lo_t,hi_t) if j else (hi_t,lo_t)
            assert round((1<<24)*exact.taylor(ll,bool(j),40)[0])==c
            assert round((1<<24)*exact.taylor(hh,bool(j),40)[1])==c
    print("four initial complex grid roots certified")
    # The period-5 word and its 2-decimation, the single-skew example at 11,
    # and the established length-17 two-word control.
    pairs=[("01221","02112"),("01112012202","02221021101"),
           ("01012212002122101","00210221111220120")]
    # The five-site real control uses F at sites 1 and 4.
    for left,right in pairs:
        x=tuple(map(int,left));y=tuple(map(int,right))
        direct_pair(x,y)
        pa,pb=profile(x),profile(y)
        assert odd_support(pa)==odd_support(pb)
        print("known pair",len(x),"odd lags",odd_support(pa))
    for p in (5,11,17):
        h=(p+1)//3
        for w in (h-1,h):
            assert literal_small(p,w)==emitted(binary,p,w,"--balanced")
        raw,hits,wit=all_small(p)
        assert (raw,hits)=={5:(1,0),11:(30,1),17:(2261,0)}[p]
        print("all two-odd-lag profiles",p,raw,"complementary profile pairs",hits,"example",wit)
    if full:
        near(binary,exact)
        for w,n in ((17,5685),(18,5666)):
            rows=emitted(binary,53,w,"--balanced")
            assert len(rows)==n
            histogram=Counter()
            for e,f,t,u in rows:
                x=digits(53,e,f)
                a,b=(f,((1<<53)-1)^e^f) if w==18 else (e,f)
                assert all((a>>(-j%53)^a>>j)&1==0 for j in range(53))
                assert all((b>>((1-j)%53)^b>>j)&1==0 for j in range(53))
                prof=profile(x)
                assert odd_support(prof)==(t,u)
                histogram[sum(d!=0 for _,d in prof[1:27])]+=1
                assert not exact.psd(e,f)
            print("all balanced records independently outside PSD ceiling",w,n,
                  "nonreal lag count min/max",min(histogram),max(histogram))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("--full",action="store_true")
    args=parser.parse_args()
    controls(args.binary,args.full)
