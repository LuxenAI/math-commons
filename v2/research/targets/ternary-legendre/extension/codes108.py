"""Classify the weight-12 boundary of the order-53 ternary self-dual codes.

Inputs are the signed filter representatives of short-filters53.md. All
field and group arithmetic here uses Python integers and the standard library.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from math import gcd, isqrt

P = 53
N = 3**26+1
BOUNDARY = (
    (11, 206158430212, 8388737, 8797167812608),
    (37, 281509336711168, 65665, 3377699720658944),
    (1, 184, 8193, 1099715575808),
    (1, 184, 8193, 177571194994688),
    (1, 65832, 8193, 2252899425992704),
    (1, 65832, 8193, 4506898229395456),
    (1, 10502656, 65, 140823387711488),
    (1, 10502656, 65, 351843762835456),
    (1, 134242306, 4097, 1172526137360),
    (1, 134242306, 4097, 562959113781504),
    (1, 167772166, 3, 3221324032),
    (1, 167772166, 3, 71193403064320),
    (3, 1048608, 142606345, 4535552581632),
    (3, 1048608, 150994961, 9070970945538),
    (3, 4196352, 1, 1686915514624),
    (3, 4196352, 1, 35184519176192),
    (0, 7, 16777281, 844424942981120),
)


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def polys(plus, minus):
    need(not plus & minus and 0 <= plus < 1<<P and 0 <= minus < 1<<P,
         "invalid coefficient masks")
    return bytes((plus>>i&1)+2*(minus>>i&1) for i in range(P))


def project(a):
    shift = 2*sum(a)%3
    return bytes((x-shift)%3 for x in a)


ONE = project(bytes([1]+[0]*(P-1)))
NEG = bytes.maketrans(bytes(range(3)), bytes((0,2,1)))


def mul(a, b):
    c = [0]*(2*P-1)
    aa = [(i,x) for i,x in enumerate(a) if x]
    bb = [(j,y) for j,y in enumerate(b) if y]
    for i,x in aa:
        for j,y in bb:
            c[i+j] += x*y
    return project(bytes((c[i]+(c[i+P] if i+P<len(c) else 0))%3 for i in range(P)))


def power(a,k):
    z=ONE
    while k:
        if k&1: z=mul(z,a)
        k//=2
        if k: a=mul(a,a)
    return z


@lru_cache(None)
def perms(k):
    return tuple(i*pow(k,P-2,P)%P for i in range(P))


def action(a,k):
    return bytes(a[i] for i in perms(k))


def shifts(a):
    return frozenset(x for w in (a,a.translate(NEG)) for j in range(P) for x in [w[j:]+w[:j]])


def slope_orbit(r):
    return set().union(*(shifts(action(r,k)) for k in range(1,P)))


def boundary():
    by_key=defaultdict(list)
    shapes=Counter()
    for ap,am,bp,bm in BOUNDARY:
        a,b = polys(ap,am),polys(bp,bm)
        wa,wb=P-a.count(0),P-b.count(0)
        need(sum(a)%3==sum(b)%3==0 and wa+wb==12, "weight or fixed entries")
        inv=power(b,3**52-2)
        r=mul(a,inv)
        need(mul(b,inv)==ONE and mul(b,r)==a and
             mul(r,action(r,P-1))==ONE.translate(NEG),"wrong slope or norm")
        # Includes swapping blocks since r^-1 = -sigma_{-1}r.
        orbit=slope_orbit(r)
        ar,br=shifts(a),shifts(b)
        need(len(ar)==len(br)==2*P,"sign-shift stabilizer")
        stabilizer=0
        for k in range(1,P):
            aa,bb=action(a,k),action(b,k)
            stabilizer += int(aa in ar and bb in br)+int(aa in br and bb in ar)
        size,rem=divmod(8*P*P*(P-1),stabilizer)
        need(rem==0,"pair orbit")
        mult,rem=divmod(size,len(orbit))
        need(rem==0,"incidence count")
        key=min(orbit)
        by_key[key].append((len(orbit),mult,wa,wb))
        shapes[tuple(sorted((wa,wb)))]+=1
    need(shapes=={(3,9):1,(4,8):4,(5,7):10,(6,6):2}, "filter families")
    hist=Counter()
    labeled_hist=Counter()
    for entries in by_key.values():
        sizes={s for s,_,_,_ in entries}
        need(len(sizes)==1, "inconsistent orbit")
        count=sum(m for _,m,_,_ in entries)
        hist[count]+=1
        labeled_hist[count]+=next(iter(sizes))
    return hist,labeled_hist,by_key


def prime(q):
    return q>=2 and all(q%i for i in range(2,isqrt(q)+1))


def mass():
    L=N//(2*P)
    t=4795973261
    need(2*P*L==N and L==5*t and prime(t),"factorization")
    for q,expected in ((P,52),(t,52),(5,4)):
        need(next(i for i in range(1,53) if pow(3,i,q)==1)==expected,"order")
    fixed=[gcd(3**i-1,L) for i in range(52)]
    need(Counter(fixed)=={1:39,5:12,L:1}, "Burnside fix counts")
    n,rem=divmod(sum(fixed),52)
    need(rem==0 and n==461151277,"Burnside")
    return n


if __name__=="__main__":
    total=mass()
    hist,labeled,rows=boundary()
    print("inequivalent codes",total,"fixed-coordinate normalizations for one permutation",8*N)
    print("classes by number of words of weight 12",dict(sorted(hist.items())))
    print("slopes by number of words of weight 12",dict(sorted(labeled.items())))
    print("minimum 12",len(rows),"minimum at least 15",total-len(rows))
    print("slope representatives with weight 12; period digits in order 0..52")
    for key,entries in sorted(rows.items()):
        print("".join(map(str,key)),entries)
