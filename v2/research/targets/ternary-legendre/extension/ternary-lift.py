"""Two missing-row lifts and the split-prime slope sieve for ternary Legendre pairs.

Default checks moments, square roots, population counts and algebraic controls.
--mate FIRST ZERO_POSITIONS solves for a normalized mate with the prescribed
zero set. Supply digits 0,1,2 and comma-separated zero-based cyclic positions.
--slopes59 recomputes the complete weight-one, -two and -three slope sieve.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
from math import comb


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def reverse(x):
    return x[:1] + x[:0:-1]


def digits(s):
    return tuple(0 if j == "0" else 1 if j == "1" else -1 for j in s)


def raw(s):
    return "".join(str(v % 3) for v in s)


def center_positions(sites, p):
    center = sum(sites) * pow(len(sites), -1, p) % p
    return tuple(sorted((j-center) % p for j in sites))


def centered(w):
    p = len(w)
    zero = [j for j,a in enumerate(w) if not a]
    c = sum(zero) * pow(len(zero), -1, p) % p
    return w[c:] + w[:c]


def moments(values, end):
    p = len(values)
    return [sum(a * pow(j,i,p) for j,a in enumerate(values)) % p for i in range(end+1)]


def check_composition(w):
    p = len(w)
    h = (p+1)//3
    return Counter(w) == {0:h-1, 1:h, -1:h}


def admissible_moments(x, zero):
    """Return the first, squared second and third signed moments allowed for the mate."""
    x = centered(x)
    p = len(x)
    need(p>5,"fourth moment requires p > 5")
    z = set(center_positions(zero,p))
    d = moments(tuple(a*a for a in x),4)
    e = moments(tuple(int(i not in z) for i in range(p)),4)
    m = moments(x,3)
    u = m[1]
    if (d[2]+e[2]-u*u) % p:
        return None
    third = (-m[3]-3*u*(d[2]-e[2])*pow(d[0],-1,p)) % p
    second_square = (-m[2]**2 + 4*u*(m[3]-third)*pow(3,-1,p)
                     -d[0]*(d[4]+e[4])-3*(d[2]**2+e[2]**2)) % p
    if second_square and pow(second_square,(p-1)//2,p) != 1:
        return None
    return (-u%p, second_square, third)


def support_counts(p):
    k = (p+1)//3-1
    tables = [[0]*(p*p) for _ in range(k+1)]
    tables[0][0] = 1
    for j in range(p):
        destinations = [((a+j)%p)*p+(b+j*j)%p for a in range(p) for b in range(p)]
        for size in range(min(k,j+1),0,-1):
            counts = tables[size]
            for idx, number in enumerate(tables[size-1]):
                counts[destinations[idx]] += number
    counts = tables[k][:p]
    need(p*sum(counts)==comb(p,k),"centered-mask coverage")
    sq = {i*i%p for i in range(p)}
    def same_class(v):
        return 0 if not v else 1 if v in sq else 2
    bins = {same_class(i):n for i,n in enumerate(counts)}
    need(all(bins[same_class(i)]==n for i,n in enumerate(counts)),"dilation classes")
    rejected = sum(a*b for i,a in enumerate(counts) for j,b in enumerate(counts) if (-i-j)%p not in sq)
    zero = sum(c*counts[-j%p] for j,c in enumerate(counts))
    return [bins[j] for j in range(3)],sum(counts)**2,rejected,zero


class Algebra:
    """Augmentation-zero ternary cyclic algebra. A word is its two disjoint sign masks."""
    def __init__(self,p):
        self.p=p
        self.m=(p-1)//2
        self.mask=(1<<p)-1
        self.identity=(self.mask^1,1)  # e=1+J for the primes used here.
        self.zero=(0,0)
        self.q=3**self.m
        need(p%3==2 and len({min(pow(3,k,p),(-pow(3,k,p))%p) for k in range(self.m)})==self.m,
             "real primitive algebra must be a field")

    def encode(self,x):
        return (sum(1<<i for i,v in enumerate(x) if v%3==1),
                sum(1<<i for i,v in enumerate(x) if v%3==2))

    def decode(self,x):
        return tuple(((x[0]>>j)&1)-((x[1]>>j)&1) for j in range(self.p))

    def add(self,x,y):
        a,b=x; c,d=y
        return ((a&~(c|d))|(c&~(a|b))|(b&d),
                (b&~(c|d))|(d&~(a|b))|(a&c))

    def shift(self,x,k):
        return ((x<<k)&self.mask)|(x>>(self.p-k))

    def mul(self,x,y):
        a,b=x; c,d=y
        v=c|d
        out=self.zero
        while v:
            bit=v&-v; k=bit.bit_length()-1; v-=bit
            term=(self.shift(a,k),self.shift(b,k))
            out=self.add(out, term[::-1] if d&bit else term)
        return out

    def perm(self,x,k):
        out=[0,0]
        for i,v in enumerate(x):
            while v:
                bit=v&-v; v-=bit
                out[i] |= 1<<((bit.bit_length()-1)*k%self.p)
        return tuple(out)

    def star(self,x):
        return self.perm(x,-1)

    def norm(self,x):
        return self.mul(x,self.star(x))

    def project(self,x):
        return self.mul(x,self.identity)

    def power(self,x,n):
        a=self.identity
        while n:
            if n&1:
                a=self.mul(a,x)
            x=self.mul(x,x)
            n//=2
        return a

    def inverse(self,x):
        need(x!=self.zero and x==self.star(x),"inverse in real primitive field")
        y=self.power(x,self.q-2)
        need(self.mul(x,y)==self.identity,"real-field inverse")
        return y

    def sqrt(self,a):
        """Tonelli-Shanks in the real primitive field, including characteristic three."""
        need(a==self.star(a),"radicand in real field")
        q=self.q
        if a==self.zero:
            return a
        if self.power(a,(q-1)//2)!=self.identity:
            return None
        odd=q-1; bits=0
        while odd%2==0:
            odd//=2; bits+=1
        z=self.power(a,(odd+1)//2)
        t=self.power(a,odd)
        if t==self.identity:
            return z
        # 1+zeta+zeta^-1 generates the real field. Search its polynomial-basis elements.
        b=self.project(self.encode(tuple(int(i in (0,1,self.p-1)) for i in range(self.p))))
        nonres=self.zero
        for v in range(1,q):
            coeff=v; h=self.zero; term=self.identity
            while coeff:
                c=coeff%3
                if c: h=self.add(h,term if c==1 else term[::-1])
                coeff//=3;term=self.mul(term,b)
            if self.power(h,(q-1)//2)==self.identity[::-1]:
                nonres=h
                break
        need(nonres!=self.zero,"nonsquare for Tonelli-Shanks")
        scale=self.power(nonres,odd)
        while t!=self.identity:
            k=0; u=t
            while u!=self.identity:
                u=self.mul(u,u);k+=1
            need(0<k<bits,"Tonelli-Shanks order")
            c=self.power(scale,1<<(bits-k-1))
            z=self.mul(z,c);scale=self.mul(c,c);t=self.mul(t,scale);bits=k
        need(self.mul(z,z)==a,"square root")
        return z


def orientations(x,zero):
    """Recover the complete set passing the mod-three norm and mixed-skew equations."""
    p=len(x); F=Algebra(p); zero=frozenset(zero)
    need(check_composition(x) and len(zero)==(p+1)//3-1 and all(0<=i<p for i in zero),
         "normalized arguments")
    X=F.encode(x);D=F.project(F.encode(tuple(a*a for a in x)))
    E=F.project(F.encode(tuple(int(j not in zero) for j in range(p))))
    cross=F.mul(X,F.star(D))
    k=F.add(F.star(cross),cross[::-1])  # yE* - E y*.
    constant=(8*((p+1)//3))%3
    target=[F.zero,F.identity,F.identity[::-1]][constant]
    t=F.add(target,F.norm(X)[::-1])
    result=set()
    for v in primitive_candidates(F,E,t,k):
        y=F.decode(v)
        if check_composition(y) and {j for j,b in enumerate(y) if not b}==zero:
            result.add(y)
    return result


def primitive_candidates(F,E,t,k):
    n=F.norm(E)
    need(n!=F.zero,"prescribed class is singular on a primitive component")
    delta=F.add(F.mul(k,k),F.mul(t,n))  # 4=1
    s=F.sqrt(delta)
    if s is None:
        return set()
    multiplier=F.mul(E,F.inverse(n))[::-1]  # 1/(2 E*)
    return {F.mul(multiplier,F.add(a,k)) for a in (s,s[::-1])}


def profiles(x,y):
    p=len(x);h=(p+1)//3
    exact=modular=True
    for s in range(1,p):
        counts=Counter((w[(j+s)%p]-w[j])%3 for w in (x,y) for j in range(p))
        exact &= all(counts[k]==n for k,n in enumerate((2*h-2,2*h,2*h)))
        # 3 divides the net oriented difference at every shift in each individual row.
        modular &= (counts[0]-(2*h-2))%3==0 and (counts[1]-counts[2])%9==0
    return modular,exact


def slope59():
    F=Algebra(59);p=59
    for w in range(1,4):
        reps={}
        for j in (range(2,p) if w==3 else (2,)):
            for signs in product((1,2),repeat=w-1):
                sites=(0,1,j)[:w]
                labels=(1,)+signs
                pts=list(zip(sites,labels))
                keys=[]
                for a,s in pts:
                    for b,_ in pts:
                        if a==b:continue
                        scale=pow(b-a,-1,p)
                        keys.append(tuple(sorted(((scale*(i-a)%p,c*s%3) for i,c in pts))))
                key=min(keys) if keys else ((0,1),)
                reps[key]=pts
        hist=Counter()
        for key in reps:
            h=F.project(F.encode(tuple(dict(key).get(j,0) for j in range(p))))
            denominator=F.add(F.identity,F.norm(h))
            if denominator==F.zero:
                hist["singular"]+=1
            else:
                d=F.decode(F.inverse(denominator))[0]%3
                hist[d]+=1
                if w==3 and d==1:print("permitted weight-3 sign pattern",key)
        need([hist[i] for i in (0,1,2,"singular")]==
             {1:[0,1,0,0],2:[2,0,0,0],3:[25,9,5,0]}[w],"slope archive")
        print("weight",w,"diagonal bins",*[hist[i] for i in (0,1,2,"singular")])


def real_digit(w):
    """Primitive real spectrum centered at 4h, encoded by its first two ternary digits."""
    p=len(w);h=(p+1)//3;q=3**((p-1)//2);pinv=pow(p,-1,9)
    ident=[(int(j==0)-pinv)%9 for j in range(p)]
    mass=2*h
    integer=[2*sum(w[j]==w[(j+s)%p] for j in range(p))-2*p+4*mass for s in range(p)]
    aug=sum(integer)*pinv
    b=[(t-aug-4*h*i)%9 for t,i in zip(integer,ident)]
    red=tuple(t%3 for t in b)
    if not any(red):
        return red,tuple(t//3 for t in b)
    def multiply(x,y):
        return [sum(x[j]*y[(i-j)%p] for j in range(p))%9 for i in range(p)]
    n=q-1;ans=ident[:]
    while n:
        if n&1:ans=multiply(ans,b)
        b=multiply(b,b);n//=2
    diff=[(v-u)%9 for v,u in zip(ans,ident)]
    need(all(t%3==0 for t in diff),"unit Fermat quotient")
    return red,tuple(t//3 for t in diff)


def compare_real(x,y):
    rx,dx=real_digit(x);ry,dy=real_digit(y)
    if any((a+b)%3 for a,b in zip(rx,ry)):
        return False
    if any(rx):
        return dx==dy
    return all((a+b)%3==0 for a,b in zip(dx,dy))


def planted_target(p):
    import random
    rng=random.Random(p)
    h=(p+1)//3; F=Algebra(p);w=[0]*(h-1)+[1,-1]*h
    rng.shuffle(w)
    e=F.project(F.encode(tuple(bool(v) for v in w)))
    y=F.encode(w);cross=F.mul(y,F.star(e))
    k=F.add(cross,F.star(cross)[::-1])
    n=F.norm(y)
    vals=primitive_candidates(F,e,n,k)
    need(y in vals and len(vals)<=2,"planted target-field mate")
    # A symmetric support and an anti-reciprocal word have discriminant zero.
    w=[0]*p
    for j in range(1,h+1):
        w[j]=1;w[-j]=-1
    e=F.project(F.encode(tuple(bool(v) for v in w)));y=F.encode(w);u=F.mul(y,F.star(e))
    k=F.add(u,F.star(u)[::-1])
    need(primitive_candidates(F,e,F.norm(y),k)=={y},"singular discriminant")


def controls():
    counts={53:([11501881027,11501880735,11501880633],371611765704728590794025,
                182300111477791383128130,7011542749145822718493),
            59:([401402328023,401402327534,401402327394],560872047012407501189274225,
                275682870565420636180036904,9506305881566228833739497)}
    for p,expected in counts.items():
        planted_target(p)
        actual=support_counts(p)
        need(actual==expected,"mask DP")
        F=Algebra(p)
        u=F.project(F.encode(tuple((j*j+j+1)%7%3 for j in range(p))))
        u=F.add(u,F.star(u))
        root=F.sqrt(F.mul(u,u))
        need(root in (u,u[::-1]),"target-field square root")
        print("support counts",p,*actual)
    for s,t in (("01221","02112"),("00202111221","01101202122"),
                ("01012212002122101","00210221111220120")):
        x,y=digits(s),digits(t);p=len(x)
        need(profiles(x,y)==(True,True),"published small positive")
        yc=centered(y);zero=frozenset(j for j,c in enumerate(yc) if not c)
        if p>5:
            require_m=admissible_moments(x,zero);m=moments(yc,3)
            need(require_m==(m[1],m[2]**2%p,m[3]),"ramified moments of a genuine mate")
        ys=orientations(x,zero)
        need(yc in ys,"primitive candidate recovery")
        need(compare_real(x,y),"positive next-digit comparison")
        print("positive recovery",p,len(ys))
    # Normalized length-59 row with constant primitive norm 2 modulo three.
    singular=digits("00211112212021100102100021012022021220102111201102020220112")
    red,next_digit=real_digit(singular)
    need(check_composition(singular) and not any(red)
         and (next_digit.count(1),next_digit.count(2))==(24,18),"zero first real digit")
    need(not compare_real(singular,singular),"nonzero additive next digit")
    p=11;x=digits("00202111221");k=3
    nphysical=nmod=nexact=0
    for zero in combinations(range(p),k):
        if sum(zero)%p:continue
        free=sorted(set(range(p))-set(zero))
        direct=set()
        for plus in combinations(free,4):
            w=[0]*p
            for j in free:w[j]=1 if j in plus else -1
            modular,real=profiles(x,w)
            nphysical+=1;nmod+=modular;nexact+=real
            if modular:direct.add(tuple(w))
            if real:
                m=moments(w,3)
                need(admissible_moments(x,zero)==(m[1],m[2]**2%p,m[3]),"moment lift")
        need(orientations(x,zero)==direct,"all physical orientations at one centered 11-mask")
    need((nphysical,nmod,nexact)==(1050,2,2),"nonreal control first row")
    print("period 11 all centered classes and orientations",nphysical,nmod,nexact)
    for xs,ys,which in (("20002002221211111","11221200021001122",0),
                        ("02020001112221121","22100212021021011",2),
                        ("01121220000221211","01220121001210221",1),
                        ("01212200110022121","01102012222102011",3)):
        x,y=digits(xs),digits(ys)
        need(profiles(x,y)[0]==bool(which&1) and compare_real(x,y)==bool(which&2),
             "separate mod-nine filters")


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--mate",nargs=2,metavar=("FIRST","ZERO_POSITIONS"))
    ap.add_argument("--slopes59",action="store_true")
    args=ap.parse_args()
    if args.mate:
        s,mask=args.mate
        need(set(s)<=set("012") and len(s) in (5,11,17,53,59),"digits or unsupported prime")
        x=digits(s);sites=tuple(map(int,mask.split(",")));zero=frozenset(sites)
        need(check_composition(x) and len(sites)==len(zero)==(len(s)+1)//3-1
             and all(0<=j<len(s) for j in zero),"normalized row and deficient sites")
        if len(x)>5:
            print("ramified first, squared second, third",admissible_moments(x,zero))
        for y in sorted(orientations(x,zero)):
            print("ternary candidate",raw(y),"full pair",profiles(x,y)[1])
    elif args.slopes59:
        slope59()
    else:
        controls()


if __name__=="__main__":main()
