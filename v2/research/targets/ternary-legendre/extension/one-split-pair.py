"""Integer controls for two ordinary reflection centers with a single unequal opposed pair."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product


def need(ok,message):
    if not ok:
        raise ArithmeticError(message)


def rows(p,count):
    """Generate each labeled centered row of the given normalized composition and split count."""
    h=(p+1)//3;half=p//2; wanted=(h-1,h,h)
    for sites in combinations(range(1,half+1),count):
        full=[i for i in range(1,half+1) if i not in sites]
        for labels in product(tuple(permutations(range(3),2)),repeat=count):
            for center in range(3):
                digits=[0]*p;digits[0]=center
                rem=[wanted[i]-(center==i) for i in range(3)]
                for i,(a,b) in zip(sites,labels):
                    digits[i]=a;digits[-i]=b;rem[a]-=1;rem[b]-=1
                if any(t<0 or t%2 for t in rem):continue
                for zero in combinations(full,rem[0]//2):
                    rest=[j for j in full if j not in zero]
                    for one in combinations(rest,rem[1]//2):
                        for j in full:digits[j]=digits[-j]=0 if j in zero else 1 if j in one else 2
                        yield tuple(digits)


def profile(x):
    p=len(x)
    result=[]
    for k in range(1,p//2+1):
        n=Counter((x[(j+k)%p]-x[j])%3 for j in range(p))
        need((n[1]-n[2])%3==0,"integer winding")
        result.append((n[0],(n[1]-n[2])//3))
    return tuple(result)


def controls(p):
    h=(p+1)//3
    one=list(rows(p,1));two=list(rows(p,2))
    counts=Counter()
    profiles=Counter(profile(x) for x in one)
    targets=Counter()
    for r,n in profiles.items():
        targets[tuple((2*h-2-e,-k) for e,k in r)]+=n
    for x in one:
        i=next(j for j in range(1,p//2+1) if x[j]!=x[-j])
        anchor=3-x[i]-x[-i]
        a=[int(d==anchor) for d in x]
        need(sum(a)==h and x[0]!=anchor,"parity of the unsplit color")
        # The choice of positive split site changes the signed winding.
        w=tuple(k for e,k in profile(x))
        oriented=tuple(a[(s-i)%p]-a[(s+i)%p] for s in range(1,p//2+1))
        need(w in (oriented,tuple(-t for t in oriented)) and any(w),"nonzero winding translate difference")
    bywind=defaultdict(list)
    for x in one:bywind[tuple(k for e,k in profile(x))].append(x)
    for x in one:
        px=profile(x);i=next(j for j in range(1,p//2+1) if x[j]!=x[-j])
        u=3-x[i]-x[-i];A=tuple(t==u for t in x)
        for y in bywind[tuple(-k for e,k in px)]:
            j=next(j for j in range(1,p//2+1) if y[j]!=y[-j])
            v=3-y[j]-y[-j]
            need(i==j and tuple(t==v for t in y)==A,"stride and common anchor")
            B=tuple(((x[d]-u)%3!=(y[d]-v)%3) for d in range(p))
            need(any(B) and not all(B) and all(B[d]==B[-d] for d in range(p)),"binary reciprocal difference")
            counts["cancelling"]+=1
    for count,lst in ((1,one),(2,two)):
        counts[count]=sum(targets[profile(y)] for y in lst)
    print(p,"centered singles",len(one),"doubles",len(two),"single-single cancelling",counts["cancelling"],
          "exact (1,1)",counts[1],"exact (1,2)",counts[2])
    return len(one),len(two),counts["cancelling"],counts[1],counts[2]


if __name__=="__main__":
    for a,b in (("01221","02112"),("00202111221","02201121012"),
                ("01012212002122101","00210221111220120")):
        h=(len(a)+1)//3
        u=profile(tuple(map(int,a)));v=profile(tuple(map(int,b)))
        need(all(e+f==2*h-2 and s+t==0 for (e,s),(f,t) in zip(u,v)),"genuine pair")
    # Both ordinary reflection centers are fixed at zero. All row labels and split positions are retained.
    for p,expected in ((5,(8,20,16,0,0)),(11,(240,1440,960,0,0)),
                       (17,(6720,63840,80640,0,0))):
        need(controls(p)==expected,"centered control census")
    for p in (53,59):
        need(len({pow(2,i,p) for i in range(p-1)})==p-1,"primitive binary Frobenius")
