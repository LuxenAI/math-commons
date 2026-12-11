"""Exact defect-template and norm certificates for ternary Legendre pairs at distance three."""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import permutations, product
from math import gcd, isqrt
from pathlib import Path
import subprocess


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def defect_digits(phases):
    # (omega**x - omega**y)/(1-omega) = (-omega)**e.
    return ([ (e + e % 2) % 3 for e in phases],
            [ (e + 1 - e % 2) % 3 for e in phases])


def balanced(p, phases):
    x, y = defect_digits(phases)
    h = (p + 1) // 3
    for u in range(3):
        common = [h - int(i == u) - x.count(i) for i in range(3)]
        if min(common) >= 0 and sorted(common[i] + y.count(i) for i in range(3)) == [h-1,h,h]:
            return True
    return False


def canonical(p, sites, phases):
    candidates = []
    for i, j, k in permutations(range(3)):
        t = (sites[k]-sites[i]) * pow((sites[j]-sites[i]) % p, p-2, p) % p
        for sign in (-1,1):
            a = sign * (phases[j]-phases[i]) % 6
            b = sign * (phases[k]-phases[i]) % 6
            candidates.append((t,a,b))
    return min(candidates)


def templates(p):
    return sorted({canonical(p,(0,1,t),(0,a,b))
                   for t in range(2,p) for a,b in product(range(6),repeat=2)
                   if balanced(p,(0,a,b))})


def reciprocal(p, key):
    t,a,b = key
    # The binary difference on the three sites is the missing color e+2 mod 3.
    colors = {0:0,1:a%3,t:b%3}
    return any(all((c-j)%p in colors and (v+colors[(c-j)%p])%3 == phase
                   for j,v in colors.items()) for c in range(p) for phase in range(3))


def multiply(x, y, modulus):
    a,b = x
    c,d = y
    return (a*c-b*d) % modulus, (a*d+b*c-b*d) % modulus


def power(x, n, modulus):
    y = (1,0)
    while n:
        if n & 1:
            y = multiply(y,x,modulus)
        x = multiply(x,x,modulus)
        n //= 2
    return y


@lru_cache(None)
def certified_prime(q):
    if q < 2**32:
        return q >= 2 and all(q % d for d in range(2,isqrt(q)+1))
    # Pocklington. The factorization of the remaining cofactor is unnecessary.
    factors = PRIME_PROOFS[q]
    known = 1
    seen = set()
    for l, exponent, a in factors:
        require(l < q and l not in seen and exponent > 0 and certified_prime(l), "invalid prime factor")
        seen.add(l)
        known *= l**exponent
        require((q-1) % known == 0 and pow(a,q-1,q) == 1, "invalid Pocklington power")
        require(gcd(pow(a,(q-1)//l,q)-1,q) == 1, "invalid Pocklington order")
    return known*known > q


def trace_table(p, q):
    require(q % (3*p) == 3*p-1 and certified_prime(q), "expected an inert prime")
    modulus = q*q
    # The prime-field polynomial u^2+u+1 is irreducible. Lift one pth root to q^2.
    for j in range(1,q):
        root = power((1,j),(q*q-1)//p,q)
        if root not in ((0,0),(1,0)):
            break
    else:
        raise ArithmeticError("no primitive root")
    z = power(root,q*q,modulus)
    require(power(z,p,modulus) == (1,0) and (z[0]%q,z[1]%q) != (1,0), "root lift")
    require(multiply(z,(z[0]-z[1],-z[1]),modulus) == (1,0), "conjugate root")
    units = [power((0,-1),i,modulus) for i in range(6)]
    row = (1,0)
    table = []
    for _ in range(p):
        table.append(tuple((2*a-b) % modulus for a,b in (multiply(row,u,modulus) for u in units)))
        row = multiply(row,z,modulus)
    return table


def check(p, keys, primes):
    witnesses = {}
    for q in primes:
        tr = trace_table(p,q)
        for key in keys:
            if key in witnesses:
                continue
            t,a,b = key
            for j in range(1,p):
                h = (4*(p+1)//3 - 3 - tr[j][a] - tr[t*j%p][b]
                     - tr[(t-1)*j%p][(b-a)%6])
                if h % q == 0 and h % (q*q):
                    witnesses[key] = (q,j,h % (q*q))
                    break
    return witnesses


def direct_small(p):
    # This enumerates each unchanged letter without any algebraic filtering.
    solutions = {}
    indexes = range(p)
    h = (p+1)//3
    for key in templates(p):
        t,a,b = key
        sites = (0,1,t)
        outside = [i for i in indexes if i not in sites]
        x,y = [0]*p,[0]*p
        u,v = defect_digits((0,a,b))
        for site,i,j in zip(sites,u,v):
            x[site],y[site] = i,j
        for rest in product(range(3),repeat=len(outside)):
            for site,i in zip(outside,rest):
                x[site] = y[site] = i
            if any(sorted(w.count(i) for i in range(3)) != [h-1,h,h] for w in (x,y)):
                continue
            for lag in range(1,p):
                counts = [0,0,0]
                for w in (x,y):
                    for i in indexes:
                        counts[(w[(i+lag)%p]-w[i])%3] += 1
                if counts != [2*h-2,2*h,2*h]:
                    break
            else:
                solutions[key] = (tuple(x),tuple(y))
                break
    return solutions


def selftest():
    five = direct_small(5)
    require(set(five) == {(2,1,3),(2,2,4),(2,3,0)}, "small positive templates")
    require(not direct_small(11), "small negative templates")
    ruled = check(5,templates(5),[29,89])
    require(not set(ruled) & set(five) and len(ruled) == 2, "local tests on known pairs")
    require(not certified_prime(15), "composite control")
    print("All-lag, all-completion controls passed at lengths 5 and 11.")



def shared_run(binary, p, key, low, high):
    """Read one complete result with a strict interval and template identity."""
    t,a,b = key
    args = [str(Path(binary).resolve()), *map(str,(p,t,a,b,low,high))]
    output = subprocess.run(args,check=True,capture_output=True,text=True).stdout.splitlines()
    require(bool(output), "empty solver report")
    fields = output[-1].split()
    require(len(fields)==22 and fields[::2] ==
            ["scope","p","positive","negative","begin","end","masks","supports","consistent","assignments","hits"],
            "malformed solver receipt")
    scope = "complete_template" if low==0 and high==1<<((p-1)//2) else "partial_template"
    require(fields[1]==scope, "interval completeness")
    values = tuple(map(int,fields[3::2]))
    support = 3 | (1<<t)
    positive = 1 | (int(a==0)<<1) | (int(b==0)<<t)
    require(values[:6]==(p,positive,support^positive,low,high,high-low), "misidentified interval")
    pairs = set()
    for row in output[:-1]:
        line = row.split()
        require(len(line)==5 and line[0]=="pair" and int(line[1])==p, "malformed pair record")
        pairs.add(tuple(map(int,line[2:])))
    require(len(pairs)==values[-1]==len(output)-1, "pair count mismatch or duplicate")
    return values[-4:],pairs


def direct_shared(p, key):
    # Independent control in base-three digits. Check all assignments and all ordered lags.
    t,a,b = key
    sites = (0,1,t)
    outside = sorted(set(range(p))-set(sites))
    h = (p+1)//3
    x,y = [0]*p,[0]*p
    u,v = defect_digits((0,a,b))
    for i,r,s in zip(sites,u,v):
        x[i],y[i] = (r+1)%3,(s+1)%3
    pairs = set()
    for common in product(range(3),repeat=p-3):
        for i,r in zip(outside,common):
            x[i]=y[i]=r
        if any(sorted(w.count(i) for i in range(3))!=[h-1,h,h] for w in (x,y)):
            continue
        for shift in range(1,p):
            delta=[(w[(i+shift)%p]-w[i])%3 for w in (x,y) for i in range(p)]
            if [delta.count(i) for i in range(3)]!=[2*h-2,2*h,2*h]:
                break
        else:
            pairs.add(tuple(sum(1<<i for i in range(p) if w[i]==digit)
                            for w,digit in ((x,0),(x,1),(y,1))))
    return pairs


def shared_exception():
    # Rebuild the one consistent large support using indexed sums and independent elimination.
    p,h=59,20
    e=[(289392238194478344>>i)&1 for i in range(p)]
    delta=[int(i in (0,1))-int(i==7) for i in range(p)]
    support=[abs(x) for x in delta]
    c=[1-x-y for x,y in zip(e,support)]
    loc=[i for i in range(p) if c[i]]
    require(sum(e)==20 and len(loc)==36 and min(c)>=0,"exception mask")
    def corr(x,y,j):
        return sum(x[i]*y[(i-j)%p] for i in range(p))
    rows=[]
    def add(indices,right):
        rows.append([i%2 for i in indices]+[right%2])
    add([1]*len(loc),len(loc)//2)
    for j in range(1,p):
        a=corr(e,support,j)-corr(support,e,j)
        b=3*corr(e,e,j)+corr(c,c,j)+corr(delta,delta,j)-(h-1)
        require(a%2==b%2==0,"exception numerator")
        add([e[(i-j)%p]-e[(i+j)%p] for i in loc],a//2)
        add([c[(i-j)%p]+c[(i+j)%p] for i in loc],b//2)
    pivots=[]
    for i in range(len(loc)):
        rank=len(pivots)
        for j in range(rank,len(rows)):
            if rows[j][i]:
                break
        else:
            continue
        rows[rank],rows[j]=rows[j],rows[rank]
        for j in range(len(rows)):
            if j!=rank and rows[j][i]:
                rows[j]=[x^y for x,y in zip(rows[j],rows[rank])]
        pivots.append(i)
    rank=len(pivots)
    require(all(not any(r) for r in rows[rank:]),"inconsistent exception")
    free=sorted(set(range(len(loc)))-set(pivots))
    weights={}
    for values in product(range(2),repeat=len(free)):
        f=[0]*len(loc)
        for i,x in zip(free,values):
            f[i]=x
        for i,row in zip(pivots,rows):
            f[i]=(row[-1]+sum(x*row[j] for j,x in zip(free,values)))%2
        weights[sum(f)]=weights.get(sum(f),0)+1
    require(len(free)==8 and 18 not in weights,"unexpected exception solutions")
    print("shared_exception",rank,weights)


def shared_controls(binary):
    for p in (5,11):
        high=1<<((p-1)//2)
        for t in range(2,p):
            for a,b in ((0,3),(3,0),(3,3)):
                key = (t,a,b)
                counts,pairs = shared_run(binary,p,key,0,high)
                require(pairs==direct_shared(p,key),"base-three control mismatch")
                split=high//2+1
                left,lp=shared_run(binary,p,key,0,split)
                right,rp=shared_run(binary,p,key,split,high)
                require(counts==tuple(i+j for i,j in zip(left,right)) and
                        pairs==lp|rp and not (lp & rp), "interval decomposition")
    print("All shared-symbol controls and split intervals passed at lengths 5 and 11.")

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--selftest",action="store_true")
    parser.add_argument("--witnesses",action="store_true",help="print q, root exponent, residue modulo q squared")
    parser.add_argument("--projected-norm",action="store_true",help="verify nine more exclusions using python-flint")
    parser.add_argument("--shared-controls",metavar="EXECUTABLE",help="check independent all-completion controls")
    parser.add_argument("--shared-sweep",metavar="EXECUTABLE",help="replay every surviving shared-symbol template in full")
    args = parser.parse_args()
    if args.shared_controls:
        shared_controls(args.shared_controls)
    if args.selftest:
        selftest()
        shared_exception()
    for p in ([args.p] if args.p else (53,59)):
        keys = templates(p)
        ruled = check(p,keys,WITNESS_PRIMES[p])
        survivors = [k for k in keys if k not in ruled]
        require((len(keys),len(ruled)) == {53:(86,59),59:(96,54)}[p], "class count")
        reflected = [k for k in survivors if reciprocal(p,k)]
        require(reflected == [(2,0,3),(2,2,4),(2,3,0)], "reciprocal coverage")
        print(p,"balanced templates",len(keys),"excluded by norm",len(ruled),
              "surviving",len(survivors),"reciprocal survivors",len(reflected))
        print("survivors",survivors)
        if args.projected_norm:
            projected_controls()
            check_projected(p)
        if args.shared_sweep:
            shared = [key for key in survivors if key[1]%3==key[2]%3==0]
            end=1<<((p-1)//2)
            total=[0,0,0,0]
            for key in shared:
                counts,pairs=shared_run(args.shared_sweep,p,key,0,end)
                for i,v in enumerate(counts):
                    total[i]+=v
                print("shared_complete",p,*key,0,end,*counts,flush=True)
                expected=(1,256,0) if p==59 and key==(7,0,3) else (0,0,0)
                require(not pairs and counts[1:]==expected, "unexpected sweep counts")
            print("shared_totals",p,len(shared),len(shared)*end,*total,flush=True)
        if args.witnesses:
            for k in sorted(ruled):
                print("witness",p,*k,*ruled[k])



def trace_polynomials(order):
    """Minimal polynomial of z + 1/z and the real power sums at order > 2."""
    from flint import fmpz_poly as Poly
    phi=Poly.cyclotomic(order)
    degree=phi.degree()//2
    variable=Poly([0,1])
    traces=[Poly([2]),variable]
    for j in range(2,order//2+1):
        traces.append(variable*traces[j-1]-traces[j-2])
    minimal=Poly([phi[degree]])
    for j in range(1,degree+1):
        minimal+=phi[degree+j]*traces[j]
    return minimal,traces


@lru_cache(None)
def real_norm(p, key, ramified=False):
    from flint import fmpz_poly as Poly
    order=p if ramified else 3*p
    f,traces=trace_polynomials(order)
    t,a,b=key
    h=Poly([4*(p+1)//3-3])
    for j,e in ((1,a),(t,b),(t-1,b-a)):
        k=(j if ramified else 3*j+p*e)%order
        h-=(-1 if e%2 else 1)*traces[min(k,order-k)]
    return int(f.resultant(h))


def field4_mul(a,b):
    c,d=multiply((a%2,a//2),(b%2,b//2),2)
    return c+2*d


def field4_power(a,n):
    v=1
    for _ in range(n):
        v=field4_mul(v,a)
    return v


def field4_resultant(f,g):
    if len(g)==1:
        return field4_power(g[0],len(f)-1)
    remainder=f.copy()
    while len(remainder)>=len(g):
        scalar=field4_mul(remainder[-1],field4_power(g[-1],2))
        shift=len(remainder)-len(g)
        for j,value in enumerate(g):
            remainder[j+shift]^=field4_mul(scalar,value)
        while remainder and not remainder[-1]:
            remainder.pop()
    if not remainder:
        return 0
    return field4_mul(field4_power(g[-1],len(f)-len(remainder)),field4_resultant(g,remainder))


@lru_cache(None)
def projection_targets(p,key):
    t,a,b=key
    h=(p+1)//3
    x,y=defect_digits((0,a,b))
    units=[power((0,1),j,p) for j in range(3)]
    modulo_p=set()
    for u in range(3):
        common=[h-int(i==u)-x.count(i) for i in range(3)]
        y_counts=[common[i]+y.count(i) for i in range(3)]
        if min(common)<0 or sorted(y_counts)!=[h-1,h,h]:
            continue
        v=y_counts.index(h-1)
        numerator=tuple(-i-j for i,j in zip(units[u],units[v]))
        v1=multiply(numerator,power((1,-1),p*p-2,p),p)
        modulo_p.add(power(v1,p-1,p))
    d=[0]*(t+1)
    d[0],d[1],d[t]=1,field4_power(2,a),field4_power(2,b)
    modulo_2=field4_resultant([1]*p,d)
    return modulo_p,modulo_2,real_norm(p,key,True)%3


def projection_passes(a,b,p,key,check_at_three=True):
    pp,two,three=projection_targets(p,key)
    return ((a%p,b%p) in pp and (a%2)+2*(b%2)==two and
            (not check_at_three or (a+b)%3==three))


def check_projected(p):
    from flint import fmpz
    keys=templates(p)
    for key,generators in PROJECTED_PRIMES[p].items():
        require(key in keys, "unknown projected template")
        norm=1
        states={power((0,-1),i,6*p) for i in range(6)}
        for a,b in generators:
            q=a*a-a*b+b*b
            require(q%3==1 and fmpz(q).is_prime(),"split factor is not a proven prime")
            norm*=q
            states={multiply(v,w,6*p) for v in states for w in ((a,b),(a-b,-b))}
        require(norm==real_norm(p,key),"incomplete real norm factorization")
        require(not any(projection_passes(a,b,p,key,False) for a,b in states),"projection has survivor")
        print("projected_exclusion",p,*key,len(states))
    count=len(PROJECTED_PRIMES[p])
    if p==53:
        key=(5,3,1)
        n=real_norm(p,key)
        forms=projected_forms(p,key,(65827,n//65827))
        require(len(forms)==4 and all(a>1 for a,b,c in forms), "principal class survives")
        print("second_subfield_exclusion",p,*key,forms)
        count+=1
    print("projected_exclusion_count",p,count)


def reduced_form(discriminant,a,b):
    """Canonical reduced positive form [a,b,c] of the given odd discriminant."""
    while True:
        b=(b+a-1)%(2*a)-a+1
        c,r=divmod(b*b-discriminant,4*a)
        require(r==0 and c>0, "invalid form")
        if a<=c:
            return (a,abs(b) if a==c else b,c)
        a,b=c,-b


def projected_forms(p,key,primes):
    """All classes representing the square-free real norm in a second CM subfield."""
    from flint import fmpz
    disc=-3*p if p%4==1 else -p
    residues={0}
    modulus=1
    for q in primes:
        require(q>2 and fmpz(q).is_prime() and gcd(q,modulus*disc)==1, "invalid form prime")
        root=int(fmpz(disc%q).sqrtmod(q))
        require((root*root-disc)%q==0, "incorrect modular square root")
        residues={b+modulus*((r-b)*pow(modulus,-1,q)%q)
                  for b in residues for r in (root,-root)}
        modulus*=q
    require(modulus==real_norm(p,key), "incomplete form factorization")
    forms=[reduced_form(disc,modulus,b if b%2 else b+modulus) for b in sorted(residues)]
    return forms


def exact_small_projection(x,y):
    """Determinant of multiplication by V in Z[omega][Z]/Phi_5, in the power basis."""
    p=len(x)
    require(p==len(y)==5, "length-five determinant control")
    digits=((0,0),(-1,0),(-1,-1))  # (omega^digit - 1)/(1 - omega)
    columns=[]
    for shift in range(p-1):
        v=[tuple(a+b for a,b in zip(digits[x[(j-shift)%p]],digits[y[(j-shift)%p]]))
           for j in range(p)]
        columns.append([(a-v[-1][0],b-v[-1][1]) for a,b in v[:-1]])
    u,v=0,0
    for perm in permutations(range(p-1)):
        sign=(-1)**sum(perm[i]>perm[j] for i in range(p-1) for j in range(i+1,p-1))
        a,b=sign,0
        for j,i in enumerate(perm):
            c,d=columns[j][i]
            a,b=a*c-b*d,a*d+b*c-b*d
        u+=a
        v+=b
    return u,v


@lru_cache(None)
def projected_controls():
    for key,(x,y) in direct_small(5).items():
        n=real_norm(5,key)
        a,b=exact_small_projection(x,y)
        require(a*a-a*b+b*b==n and projection_passes(a,b,5,key),
                "explicit positive determinant violates projection")
        bound=isqrt(4*n//3)
        require(any(a*a-a*b+b*b==n and projection_passes(a,b,5,key)
                    for a in range(-bound,bound+1) for b in range(-bound,bound+1)),
                "projected norm rejected a known pair")
    # Frobenius on F4 and explicit linear-factor resultant controls.
    for a in range(4):
        require(field4_power(a,4)==a,"F4 Frobenius")
    require(field4_resultant([1,1],[2,1])==3 and field4_resultant([1,1,1],[2,1])==0,
            "F4 resultant control")
    print("Projected norm controls passed on all three genuine length-5 templates.")


# Each row is a list of Eisenstein prime generators (a,b): a+b*omega.
PROJECTED_PRIMES = {53: {(3, 1, 4): ((83, 26),
                  (9386061905974061223628568615844983265255408607, 2172307632183638627876721800564646745601578396)),
      (6, 3, 2): ((651305857595475580523388635398203577863185648773,
                   596824617193364312301032502822168491095501003912),),
      (7, 1, 4): ((663848413131473174188671902383741671575907050901,
                   579234816411049404338406394579119879295875533666),),
      (8, 1, 4): ((81, 74),
                  (11619, 4912),
                  (899610114010913850500355205992456194198531, 282094080934987588627805331051347626349274))},
 59: {(7, 1, 4): ((117, 58),
                  (149, 56),
                  (432210364933177999167896911260263635154102940229617,
                   251900455043244300263685475841665367088383220114002)),
      (19, 3, 2): ((5689091920844094878059434683535150594744417768356768711,
                    3471300605248146593390692620807168313252672425493976754),),
      (25, 2, 3): ((387, 218),
                   (16964729989051344930546877158166111518443939998336579,
                    10089510971524029739723258202220931300085818749457222)),
      (25, 3, 2): ((193, 268),
                   (22156282114170108158559831138718239112658001396641429,
                    3207448067593646028120598413988087200133394411083590))}}

# Finite certificate. Each q below removes at least one defect class.
WITNESS_PRIMES = {
    53: (
        317, 953, 1907, 2543, 2861,
        4451, 5087, 6359, 9857, 12401,
        17489, 23531, 28619, 68687, 112253,
        133241, 225779, 271571, 307823, 434387,
        447107, 740303, 839837, 1685399, 43873187,
        85150859, 253506419, 459202493, 3481558763, 63066033161,
        92182500167, 106972359941, 1795341148157, 5389624221119, 51149692950401,
        92456143664201, 2116494607595297, 78945765725385567431, 104484647337434263397, 260447958578714286469493,
        1998463349261049303004877, 27730804466021708850353531, 66757637514521805529343882763341, 5849030716110548040903422053005386607552735311, 625846286986112598619071962359330860378921972257,
    ),
    59: (
        353, 1061, 2477, 3539, 7433,
        9203, 14159, 31859, 40709, 46727,
        51329, 51683, 93809, 272933, 2348081,
        3080153, 8476883, 15945221, 105961403, 186492863,
        904803113, 1091364653, 1283209643, 10006726859, 12048090869,
        108524017787, 940875105827, 40463253963491, 662587719978461, 3119033993559119,
        82235783630691203, 14320165431192706118839211501, 54071149734174344207158099199, 1317549548757472634502186740897, 1824014634936609431223184875881,
        17638764577626616198621710557554690793, 8990773003502760479674068663584352568896809,
    ),
}

PRIME_PROOFS = {
    10006726859: ((13241, 1, 2), (2111, 1, 2)),
    12048090869: ((2658449, 1, 2),),
    12569170667: ((837833, 1, 2),),
    63066033161: ((121280833, 1, 2),),
    63649201433: ((345919573, 1, 2),),
    78651816107: ((4229047, 1, 2),),
    85183900229: ((132273137, 1, 2),),
    92182500167: ((362923229, 1, 2),),
    100553365337: ((12569170667, 1, 2),),
    106972359941: ((41759, 1, 2), (367, 1, 2)),
    108524017787: ((49194931, 1, 2),),
    118054181933: ((8647391, 1, 2),),
    120403320109: ((568831, 1, 2),),
    184681422257: ((66720167, 1, 2),),
    220632347417: ((2121464879, 1, 2),),
    223426764731: ((1184471, 1, 2),),
    294877689721: ((1805521, 1, 2),),
    301516814299: ((422292457, 1, 2),),
    448835287039: ((5224969, 1, 2),),
    485652118291: ((981889, 1, 2),),
    711744546889: ((3295113643, 1, 2),),
    940875105827: ((94253, 1, 2), (5503, 1, 2)),
    1068689870933: ((535415767, 1, 2),),
    1795341148157: ((448835287039, 1, 2),),
    5389624221119: ((4263869, 1, 2),),
    8315030823977: ((727346993, 1, 2),),
    8446482688309: ((100553365337, 1, 2),),
    33953736270739: ((120403320109, 1, 2),),
    34966952516953: ((485652118291, 1, 2),),
    40463253963491: ((258007103, 1, 2),),
    51149692950401: ((6886807, 1, 2), (211, 1, 2)),
    68054108573093: ((7173821, 1, 2), (33403, 1, 2)),
    92456143664201: ((278986553, 1, 2),),
    662587719978461: ((1068689870933, 1, 2),),
    2116494607595297: ((63773011, 1, 2),),
    3119033993559119: ((1168969, 1, 2), (237257, 1, 2)),
    4357076151763949: ((8315030823977, 1, 2),),
    17343608448408689: ((34966952516953, 1, 2),),
    41117891815345601: ((7640161, 1, 2), (30859, 1, 2)),
    82235783630691203: ((41117891815345601, 1, 2),),
    1681293064279235723: ((9628393, 1, 2), (186877, 1, 2)),
    16441740809091437173: ((17343608448408689, 1, 2),),
    78945765725385567431: ((184681422257, 1, 2),),
    104484647337434263397: ((168359501, 1, 2), (55829831, 1, 2)),
    118197593709644789443: ((301516814299, 1, 2),),
    156796334354726524291: ((711744546889, 1, 2),),
    294624387532482224513: ((78651816107, 1, 2),),
    260447958578714286469493: ((294624387532482224513, 1, 2),),
    1998463349261049303004877: ((118054181933, 1, 2), (4592953, 1, 2)),
    27730804466021708850353531: ((16441740809091437173, 1, 2),),
    45219341965908714280687741: ((63649201433, 1, 2), (1649821969, 1, 2)),
    14320165431192706118839211501: ((294877689721, 1, 2), (20624987, 1, 2)),
    54071149734174344207158099199: ((156796334354726524291, 1, 2),),
    1317549548757472634502186740897: ((203830667, 1, 2), (174000163, 1, 2)),
    1824014634936609431223184875881: ((68054108573093, 1, 2), (220632347417, 1, 2)),
    66757637514521805529343882763341: ((118197593709644789443, 1, 2),),
    17638764577626616198621710557554690793: ((4357076151763949, 1, 2), (85183900229, 1, 2)),
    8990773003502760479674068663584352568896809: ((45219341965908714280687741, 1, 2),),
    5849030716110548040903422053005386607552735311: ((1681293064279235723, 1, 2), (223426764731, 1, 2)),
    625846286986112598619071962359330860378921972257: ((33953736270739, 1, 2), (8446482688309, 1, 2)),
}


if __name__ == "__main__":
    main()
