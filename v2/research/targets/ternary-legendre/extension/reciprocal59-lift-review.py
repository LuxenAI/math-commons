"""Literal short-period audit and period-59 necessary prime-factor and composition tests."""
from collections import Counter
from math import comb
from pathlib import Path
import re
from itertools import product
from argparse import ArgumentParser

BAR=(0,1,3,2)
MUL=((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))
ROOTS=((0,0),(1,0),(0,1),(-1,-1))
EXPS=(None,0,1,2)

def check(ok,msg):
    if not ok: raise ArithmeticError(msg)

def dag(x):
    return tuple(BAR[x[-i%len(x)]] for i in range(len(x)))

def xor(x,y):
    return tuple(i^j for i,j in zip(x,y))

def conv(x,y):
    n=len(x)
    res=[0]*n
    for i,a in enumerate(x):
        if a:
            for j,b in enumerate(y):
                res[(i+j)%n]^=MUL[a][b]
    return tuple(res)

def pack(x):
    return sum(z<<(2*i) for i,z in enumerate(x))

def unpack(x,n):
    return tuple((x>>(2*i))&3 for i in range(n))

def trace_profiles(m,b):
    n=len(m);piv={};null=[]
    def red(x,v=0):
        while x and x.bit_length() in piv:
            u,w=piv[x.bit_length()];x^=u;v^=w
        return x,v
    for j in range(n//2+1):
        if not m[j]:
            for c in ((1,) if not j else (1,2)):
                x=[0]*n;x[j]=c;x[-j%n]=BAR[c]
                r,k=red(pack(conv(m,x)),pack(x))
                if r:piv[r.bit_length()]=r,k
                else:null.append(k)
    r,k=red(pack(conv(m,b)))
    return None if r else (k,null)

def sign_group(m,g):
    n=len(m);pos=[j for j in range(1,n//2+1) if m[j]]
    msum=m.count(1)-m.count(3);odd=msum%2
    for mask in range(1<<(len(pos)+bool(m[0]))):
        a=[0]*n
        for i,j in enumerate(pos):
            bit=(mask>>i)&1
            if bit:a[j]=m[j]
            if bit^((g>>i)&1):a[-j]=m[-j]
        if m[0] and (mask>>len(pos))&1:a[0]=1
        first=pos[0] if pos else 0
        if not odd and a[first]:continue
        diff=tuple(sum((1-2*bool(a[j]))*ROOTS[c][r] for j,c in enumerate(m)) for r in (0,1))
        if diff==(odd,0):yield tuple(a)

def targets(m):
    n=len(m);u=(n+1)//3;w=n-m.count(0)
    ds=[(0,1,1)] if (m.count(1)-m.count(3))%2 else [(2,0,0),(0,2,0),(0,0,2)]
    out=[]
    for d in ds:
        totals=[2*u-d[j-1]-(w-m.count(j)) for j in (1,2,3)]
        if min(totals)>=0 and all(v%2==0 for v in totals):
            out.append(tuple(v//2 for v in totals))
    return out

def composition(m,h,goals):
    n=len(m);free=[h[i] for i in range(1,n//2+1) if not m[i]]
    z=free.count(0);a=free.count(1);ns=len(free)-z-a
    fixed=int(not m[0] and not h[0]);binary=int(not m[0] and h[0]!=0)
    options=[]
    for one,omega,_ in goals:
        k,rem=divmod(one-ns-fixed,2)
        middle=omega-z+k
        if not rem and 0<=k<=z and 0<=middle<=2*a+ns+binary and (ns+binary or not middle%2):
            options.append(k)
    return options,z

def representative(m,h):
    t=[0]*len(m)
    for j in range(len(m)//2+1):
        if not m[j]:
            if j==0:t[j]=2 if h[j] else 1
            else:
                t[j]=next(x for x in (1,2,3) if x!=h[j])
                t[-j]=BAR[t[j]^h[j]]
    return tuple(t)

def literal(m,a,t):
    n=len(m);x=[];y=[]
    for j,c in enumerate(m):
        if not c:x.append(EXPS[t[j]]);y.append(EXPS[t[j]])
        else:
            neg=bool(a[j])
            x.append((EXPS[c]+1+neg)%3);y.append((EXPS[c]+2-neg)%3)
    res=[]
    for s in range(n):
        count=Counter((w[(j+s)%n]-w[j])%3 for w in (x,y) for j in range(n))
        res.append((count[0]-count[2]+2-(2*n+2)*(s==0),count[1]-count[2]))
    return x,y,res

class Field:
    def __init__(self,m):
        self.n=n=len(m);self.f=f=(n-1)//2;self.all=(1<<n)-1
        q={i*i%n for i in range(1,n)}
        nr=set(range(1,n))-q
        # q^2+q+(p+1)/4=0. Lift each of the two periods to a cube root modulo four.
        check(len(q)==f and pow(2,f,n)==n-1 and len({pow(2,i,n) for i in range(n-1)})==n-1,
              "requires 2 primitive and period p = 3 modulo 4")
        for sites in (q,nr):
            square=Counter((i+j)%n for i in sites for j in sites)
            coeff=[square[i]+(i in sites)+((n+1)//4 if i==0 else 0) for i in range(n)]
            check(len(set(coeff))==1,"quadratic period identity in the cyclotomic quotient")
        self.sites=[set(),{0},q,nr]
        correction=(-((1-(n+1)//4)//2))%2
        check((1-(n+1)//4)%2==0,"period lift")
        self.correction=2*correction
        self.w=self.reduce(sum(1<<i for i in q))
        if self.eval(m):
            self.w^=1;self.sites[2],self.sites[3]=self.sites[3],self.sites[2]
        check(not self.eval(m),"requires a primitive zero")
        a=[0]*n
        for i,c in enumerate(m):
            if c:
                for j in self.sites[c]:a[(i+j)%n]+=1
                if c>1:a[i]+=self.correction
        a=[(v-a[-1])%4 for v in a[:-1]]
        check(all(v%2==0 for v in a),"missing-root half integrality")
        self.mu=sum((v//2)<<i for i,v in enumerate(a))
        check(self.bar(self.mu)==self.mu,"real missing-root carry")
    def reduce(self,v):
        return v^self.all if v>>(self.n-1) else v
    def rot(self,v,s):
        return ((v<<s)&self.all)|(v>>(self.n-s))
    def eval(self,x):
        # In F2[Z]/Phi, coefficients are 0,1,w,1+w.
        a=sum((c&1)<<i for i,c in enumerate(x))
        b=sum((c>>1)<<i for i,c in enumerate(x))
        return self.reduce(a)^self.mul(self.reduce(b),self.w)
    def mul(self,x,y):
        v=0
        while y:
            j=(y&-y).bit_length()-1;y&=y-1;v^=self.rot(x,j)
        return self.reduce(v)
    def bar(self,x):
        n=self.n
        return self.reduce(sum(((x>>i)&1)<<((-i)%n) for i in range(n-1)))
    def inv(self,x):
        a,b,u,v=x,self.all,1,0
        check(x!=0,"inverse of zero")
        while a!=1:
            k=a.bit_length()-b.bit_length()
            if k<0:a,b=b,a;u,v=v,u;k=-k
            a^=b<<k;u^=v<<k
        while u.bit_length()>=self.n:u^=self.all<<(u.bit_length()-self.n)
        return u
    def real(self,x):
        check(self.bar(x)==x,"real-field representation required")
        z=x^(self.all if x&1 else 0)
        return (z>>1)&((1<<self.f)-1)
    def norm(self,x):
        return self.mul(x,self.bar(x))
    def rootbits(self,x):
        v=self.real(self.norm(x^self.mu))
        z=0
        for i in range(1,self.f+1):
            if v>>(i-1)&1:
                j=(i*((self.n+1)//2))%self.n;z|=1<<(min(j,self.n-j)-1)
        return z
    def bit(self,t):
        return bin(t).count("1")%2

def sample(nweight,center,low,high,profile_count=48,group_count=16):
    n=59;m=[0]*n;m[0]=center
    for j in range(1,30):
        m[j]=(low>>(j-1)&1)+2*(high>>(j-1)&1)
        m[-j]=BAR[m[j]]
    m=tuple(m);F=Field(m);goals=targets(m);np=(nweight-center)//2
    check(n-m.count(0)==nweight,"mask weight")
    stats=Counter()
    for r in range(1<<np):
        # An odd multiplication traverses all sign-trace group numbers.
        g=(r*197)%(1<<np)
        orientations=list(sign_group(m,g))
        if not orientations:continue
        b=xor(orientations[0],dag(orientations[0]))
        span=trace_profiles(m,b)
        if span is None:continue
        stats["groups"]+=1
        rootbits=[F.rootbits(F.eval(a)) for a in orientations]
        base,null=span
        for j in range(min(1<<len(null),profile_count)):
            code=base
            bits=(j*33767+11923)%(1<<len(null))
            for i,v in enumerate(null):
                if bits>>i&1:code^=v
            h=unpack(code,n);t=representative(m,h)
            v=F.eval(h);nori=len(orientations)
            flat,both=composition(m,h,goals)
            stats["profiles"]+=1;stats["systems"]+=nori
            stats["composition"]+=nori*bool(flat)
            stats["profile_cut"]+=int(not flat)
            if flat and all(k==0 or k==both for k in flat) and both:stats["extreme_profiles"]+=1
            if v:
                inv=F.real(F.inv(v));passed=sum(F.bit(l&inv) for l in rootbits)
            else:passed=nori;stats["zero_traces"]+=1
            stats["prime"]+=passed;stats["combined"]+=passed*bool(flat)
            if j==0:
                a=orientations[-1];_,_,res=literal(m,a,t)
                check(all((i%2,j%2)==(0,0) for i,j in res),"mod-four baseline")
                div=tuple((i//2%2)+2*(j//2%2) for i,j in res)
                tval=F.eval(t);aval=F.eval(a)
                exact=F.norm(tval^F.mu)^F.norm(aval^F.mu)
                check(F.eval(div)==exact,"indexed integral half residual")
                stats["nonzero_carry_correction"]+=exact!=(F.norm(tval)^F.norm(aval))
                if v:check(F.bit(F.rootbits(tval)&inv)==1,"planted prime constraint")
                stats["literal_controls"]+=1
        if stats["groups"]==group_count:break
    print(nweight,"carry",F.mu,"goals",goals,"counts",dict(sorted(stats.items())))
    return tuple(stats[key] for key in ("systems","composition","prime","combined"))

def ei_mult(a,b):
    x,y=a;u,v=b
    return x*u-y*v,x*v+y*u-y*v

def half_product(x,y):
    n=len(x);a=[0]*n;b=[0]*n
    for i,u in enumerate(x):
        for j,v in enumerate(y):
            p,q=ei_mult(ROOTS[u],ROOTS[v]);k=(i+j)%n;a[k]+=p;b[k]+=q
    check(all(not ((u|v)&1) for u,v in zip(a,b)),"ordinary half product")
    return tuple((u//2%2)+2*(v//2%2) for u,v in zip(a,b))

def short_audit():
    n=5;ones=(1,)*n;stats=Counter();true=set();recovered=set();profiles={}
    # Oracle: enumerate all labeled balanced words in each row, with no m assumption in the generator.
    words=[w for w in product((1,2,3),repeat=n) if sorted(Counter(w).values())==[1,2,2]]
    wc={w:[Counter((EXPS[w[(s+j)%n]]-EXPS[t])%3 for j,t in enumerate(w)) for s in range(1,n)] for w in words}
    for x in words:
        for y in words:
            m=xor(x,y)
            if m!=dag(m) or not any(m):continue
            if all(all(a[c]+b[c]==(2 if not c else 4) for c in range(3)) for a,b in zip(wc[x],wc[y])):
                true.add((x,y))
    for center,c,d in product((0,1),range(4),range(4)):
        m=(center,c,d,BAR[d],BAR[c]); support=[i for i,v in enumerate(m) if v]
        if not support:continue
        principal,trace_ok,_=group_coverage(m)
        for g in range(1<<(len(support)//2)):
            direct=list(sign_group(m,g))
            check(len(direct)==principal.get(g,0),"all normalized sign multiplicities at period 5")
            if direct:
                b=xor(direct[0],dag(direct[0]))
                has_trace=trace_profiles(m,b) is not None
                check(has_trace==(g in trace_ok),"independent trace group audit at 5")
        possible=targets(m)
        free=[i for i in range(n) if i not in support]
        for o in product((False,True),repeat=len(support)):
            a=[0]*n
            for i,neg in zip(support,o):
                if neg:a[i]=m[i]
            a=tuple(a);b=xor(a,dag(a))
            both=tuple(z if u and v else 0 for z,u,v in zip(m,a,dag(a)))

            for values in product((1,2,3),repeat=len(free)):
                t=[0]*n
                for i,val in zip(free,values):t[i]=val
                t=tuple(t);x,y,rr=literal(m,a,t);stats["all_physical"]+=1
                if sorted(Counter(x).values())!=[1,2,2] or sorted(Counter(y).values())!=[1,2,2]:
                    balanced=False
                else:balanced=True
                h=xor(t,dag(t));H=xor(h,b)
                r1=tuple((u%2)+2*(v%2) for u,v in rr)
                check(r1==conv(m,H),"direct first digit at 5")
                if balanced:
                    check(bool(composition(m,h,possible)[0]),"composition necessity on a physical pair")
                if any(r1):stats["fail_mod4"]+=1;continue
                stats["pass_mod4"]+=1
                z=tuple(tv if not hv else 0 for tv,hv in zip(t,h))
                half=half_product(m,H);unused=conv(m,z)
                rhs=ones
                for term in (conv(t,dag(t)),conv(m,m),conv(a,dag(a)),half,unused,conv(m,both)):
                    rhs=xor(rhs,term)
                r2=tuple((u//2%2)+2*(v//2%2) for u,v in rr)
                check(rhs==r2,"direct second digit at 5")
                stats["half_matters"]+=any(half);stats["zero_pair_carry_matters"]+=any(unused)
                stats["changed_center_carry_matters"]+=bool(m[0] and a[0])
                key=m,h
                profiles.setdefault(key,set()).add(tuple(t.count(i) for i in (1,2,3)))
                if any(r2):stats["fail_mod8"]+=1;continue
                stats["pass_mod8"]+=1
                if balanced and all(u==v==0 for u,v in rr):
                    pair=tuple(t+1 for t in x),tuple(t+1 for t in y)
                    recovered.add(pair)
                    stats["true_center_changed"]+=bool(m[0])
                    stats["true_center_nontrivial_trace"]+=bool(not m[0] and h[0])
                    stats["true_even_principal"]+=not ((m.count(1)-m.count(3))%2)
    check(true==recovered and bool(true),"all actual exact pairs recovered")
    for (m,h),countset in profiles.items():
        for a in range(n+1):
            for b in range(n-a+1):
                goal=(a,b,n-sum(bool(x) for x in m)-a-b)
                if min(goal)<0:continue
                exists=bool(composition(m,h,[goal])[0])
                check(exists==(goal in countset),"sufficiency of exact free composition")
    principal, compatible, nullity = group_coverage((0,1,2,3,1))
    check(principal == {0: 1, 1: 2} and compatible == {0: (1,1)} and nullity == 0,
          "planted incompatible trace group")
    check((stats["all_physical"],stats["pass_mod4"],stats["pass_mod8"],len(true))==(1962,282,32,30),
          "period-five complete coverage")
    stats["true"]=len(true)
    print("period 5",dict(sorted(stats.items())))

def local11():
    # A genuine primitive-zero m is unnecessary to test all possible norms and traces.
    f=Field([0]*11);q=1<<5
    check(f.mu==0,"zero carry")
    for i in range(1,6):
        for j in range(1,6):
            e=f.reduce(1<<i)^f.reduce(1<<(11-i));z=f.reduce(1<<j)^f.reduce(1<<(11-j))
            check(f.bit(f.real(f.mul(e,z)))==(i==j),"self-dual real basis")
    possible={}
    for t in range(q*q):
        h=t^f.bar(t);possible.setdefault(f.norm(t),set()).add(h)
    for norm,hs in possible.items():
        a=next(a for a in range(q*q) if f.norm(a)==norm)
        v=f.rootbits(a)
        for z in range(q*q):
            if f.bar(z)==z:
                check((z in hs)==(z==0 or f.bit(v&f.real(f.inv(z)))==1),
                      "primitive trace iff at 11")
    print("period 11",len(possible),"norms and",q,"real traces")

def word(center,low,high):
    check(center in (0,1) and all(0<=val<1<<29 for val in (low,high)),"invalid 59-point masks")
    m=[0]*59;m[0]=center
    for j in range(1,30):
        m[j]=(low>>(j-1)&1)+2*(high>>(j-1)&1)
        m[-j]=BAR[m[j]]
    check(any(m),"zero difference")
    return tuple(m)


def binom(n,k):
    return comb(n,k) if 0<=k<=n else 0


def sign_total(m,g):
    """Number of normalized signs, from independent integer coordinate counts."""
    pos=[j for j in range(1,len(m)//2+1) if m[j]]
    real_same=real_opp=cplx_same=cplx_opp=0
    for i,j in enumerate(pos):
        if m[j]==1:
            if g>>i&1:real_opp+=1
            else:real_same+=1
        else:
            if g>>i&1:cplx_opp+=1
            else:cplx_same+=1
    if cplx_opp%2:return 0
    unit=(m.count(1)-m.count(3))%2
    singles=cplx_same+int(bool(m[0]))
    count=0
    for k in range(real_same+1):
        # Positive signs on k of the real same-sign pairs each contribute +2.
        numerator=unit-2*(2*k-real_same)+singles
        if numerator%2==0:count+=comb(real_same,k)*binom(singles,numerator//2)
    count*=comb(cplx_opp,cplx_opp//2)*(1<<real_opp)
    if not unit:
        check(count%2==0,"fixed point of row exchange")
        count//=2
    return count


def group_coverage(m):
    n=len(m);pos=[j for j in range(1,n//2+1) if m[j]]
    def elem(j,c):
        col=[0]*n;col[j]=c;col[-j%n]=BAR[c]
        return col
    piv={}
    def residue(v):
        for k in sorted(piv,reverse=True):
            if (v>>k)&1:v^=piv[k]
        return v
    for j in range(n//2+1):
        if m[j]:continue
        for c in ((1,2) if j else (1,)):
            r=residue(pack(conv(m,elem(j,c))))
            if r:piv[r.bit_length()-1]=r
    quot=[residue(pack(conv(m,elem(j,m[j])))) for j in pos]
    null=m.count(0)-len(piv);expected={};principal={}
    for g in range(1<<len(pos)):
        signs=sign_total(m,g)
        if not signs:continue
        principal[g]=signs
        target=0
        for i,col in enumerate(quot):
            if g>>i&1:target^=col
        if not target:expected[g]=(signs,1<<null)
    return principal,expected,null


def expected_groups(center, lo, hi):
    """Return (trace_nullity, {compatible_group_id: normalized_orientation_count})."""
    _,groups,nullity=group_coverage(word(center,lo,hi))
    return nullity,{g:count for g,(count,_) in groups.items()}


def verify_receipt(m,log):
    principal,expected,null=group_coverage(m)
    lines=Path(log).read_text().splitlines()
    msum=m.count(1)-m.count(3)
    header=(f"missing-root sum {msum} delta sum {msum%2} principal orientation groups {len(principal)} "
            f"principal signs {sum(principal.values())} trace rank {m.count(0)-null} nullity {null}")
    check(lines and lines[0]==header,"principal counts and trace matrix rank")
    found={}
    for line in lines[1:]:
        match=re.fullmatch(r"group (\d+) signs (\d+) trace profiles (\d+) lifted (\d+) balanced (\d+)",line)
        check(match is not None,"malformed group line")
        g,signs,traces,lift,balanced=map(int,match.groups())
        check(g not in found and lift<=signs*traces,"invalid group detail")
        found[g]=(signs,traces)
    check(found==expected,"incomplete or misstated trace/sign group coverage")
    print("verified",len(expected),"groups",sum(x*y for x,y in expected.values()),"orientation/trace systems")


def planted_cpp(src):
    """Substitute a nonzero known RHS into the pinned C++ lift and check a physical solution."""
    from hashlib import sha256
    from tempfile import TemporaryDirectory
    import subprocess
    source=Path(src).read_bytes()
    check(sha256(source).hexdigest()=="1f4ef526c46b42a53b3d2d937145ecf57f36b8f3f0a2d2e45d5660674b0cdd6d",
          "unexpected C++ hash")
    with TemporaryDirectory() as tmp:
        for center,low,high,onepairs in ((0,545,277119008,7),(1,134217761,201328130,7)):
            m=word(center,low,high);a=next(sign_group(m,0));t=[0]*59
            if not m[0]:t[0]=1
            for j in range(1,30):
                if not m[j]:
                    if onepairs:t[j]=1;onepairs-=1
                    else:t[j]=2
                    t[-j]=BAR[t[j]]
            x,y,r=literal(m,a,t);check(sorted(Counter(x).values())==sorted(Counter(y).values())==[19,20,20],"plant balance")
            check(all(not ((u|v)&1) for u,v in r),"plant has first digit zero")
            packed=sum(((r[j][0]//2)%2)<<j for j in range(30)) | sum(((r[j][1]//2)%2)<<(j+29) for j in range(1,30))
            check(packed!=0,"plant must be inhomogeneous")
            pos=[j for j in range(1,30) if m[j]]
            sites=[k for j in pos for k in (j,59-j)]+([0] if center else [])
            sig=sum(int(bool(a[j]))<<i for i,j in enumerate(sites))
            coded=[sum(((c>>bit)&1)<<j for j,c in enumerate(t)) for bit in (0,1)]
            cp=source.decode()
            for old,new in (("lift.solve(rhs ^ sr.rhs, masks)",f"lift.solve(rhs ^ sr.rhs ^ U({packed}), masks)"),
                            ("parity(a, v) == 0,",f"parity(a, v) == U({packed}),")):
                check(cp.count(old)==1,"expected single point of RHS injection");cp=cp.replace(old,new)
            f=Path(tmp)/"plant.cpp";exe=Path(tmp)/"plant";f.write_text(cp)
            subprocess.run(["c++","-O2","-std=c++17",str(f),"-o",str(exe)],check=True)
            out=subprocess.run([str(exe),"--word",str(center),str(low),str(high),"0","1","1"],
                               capture_output=True,text=True,check=True)
            hits={tuple(map(int,s.split()[1:4])) for s in out.stdout.splitlines() if s.startswith("hit ")}
            check((sig,*coded) in hits,"physical planted filling missing from actual C++ enumeration")
            print("period 59 planted weight",59-m.count(0),"RHS",packed,"balanced hits",len(hits))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--profiles",type=int,default=48)
    parser.add_argument("--groups",type=int,default=16)
    parser.add_argument("--receipt",nargs=4,metavar=("CENTER","LOW","HIGH","GROUP_LOG"),
                        help="verify exact group IDs, multiplicities and first-lift dimensions")
    parser.add_argument("--plant-cpp",metavar="SOURCE",help="test the pinned production solver with two planted RHSs")
    args=parser.parse_args()
    if args.receipt:
        c,l,h,log=args.receipt
        verify_receipt(word(int(c),int(l),int(h)),log)
        raise SystemExit(0)
    if args.plant_cpp:
        planted_cpp(args.plant_cpp)
        raise SystemExit(0)
    check(args.profiles>0 and args.groups>0,"positive sample dimensions required")
    short_audit()
    local11()
    for row in ((14,0,545,277119008),(15,1,134217761,201328130),(16,0,72484865,133126),
                (17,1,4210691,34226690),(18,0,33691746,2498),(19,1,101728300,2316),
                (20,0,278495380,28),(21,1,134354309,224)):
        counts=sample(*row,args.profiles,args.groups)
        if (args.profiles,args.groups)==(48,16):
            expected={14:(13344,12890,6749,6499),15:(13344,12790,6615,6305),
                      16:(13920,13600,6962,6812),17:(49248,48118,24780,24234),
                      18:(46464,45348,23416,22844),19:(87696,83445,43709,41602),
                      20:(91968,79488,46045,39872),21:(89952,77428,44966,38742)}
            check(counts==expected[row[0]],"reference sample counts")
