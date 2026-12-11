"""Check all directed shifts and affine distances of the four length-53 witnesses.

Run with --lags to print every ordered difference triple, in shift order.
"""
import argparse
from collections import Counter
from itertools import permutations, product

WITNESSES = {
    "free": (360, "21112100220021100012022220121110220010022021121020111",
             "11022210001201010200101210010211212122022122001220121"),
    "released": (324, "01221002112111221000201220010121020001212112112002022",
                 "02112001121212122000201210000221020002221121211001211"),
    "structured": (216, "00121110211122102200101020220201010021022221120121120",
                   "00212220122211201200101010220101010022011112210212210"),
    "modular": (1404, "22101220000122010101220221102122121221002101111002001",
                "02201111120120022022210200012210020120022101112111102"),
}
POSITIVE = ("01012212002122101","00210221111220120")
PERM = list(permutations(range(3)))


def check(ok, why):
    if not ok:
        raise ValueError(why)


def counts(w, s):
    p = len(w)
    row = [0,0,0]
    for i in range(p):
        row[(w[(i+s)%p]-w[i])%3] += 1
    return tuple(row)


def affine_distance(x,y):
    p = len(x)
    best = p
    for d in range(1,p):
        for shift in range(p):
            confusion = [[0]*3 for _ in range(3)]
            for i,v in enumerate(y):
                confusion[x[(d*i+shift)%p]][v] += 1
            matches = max(sum(confusion[a][perm[a]] for a in range(3)) for perm in PERM)
            best = min(best,p-matches)
    return best


def check_word(name, expected, xs, ys, show_lags):
    x,y = list(map(int,xs)),list(map(int,ys))
    p = len(x)
    target = ((2*p-4)//3,(2*p+2)//3,(2*p+2)//3)
    shape = ((p-2)//3,(p+1)//3,(p+1)//3)
    check(all(tuple(w.count(i) for i in range(3))==shape for w in (x,y)), "composition")
    hist, errors, nonreal, combined, modular_bad = Counter(), Counter(), [0,0], 0, 0
    for s in range(1,p):
        a,b = counts(x,s),counts(y,s)
        for i,v in enumerate((a,b)):
            nonreal[i] += v[1] != v[2]
        n = tuple(u+v for u,v in zip(a,b))
        combined += n[1]!=n[2]
        modular_bad += sum(w[i]*w[(i+s)%p] for w in (x,y) for i in range(p))%3 != 0
        hist[n] += 1
        h,k,l = [i-j for i,j in zip(n,target)]
        errors[h*h+k*k+l*l-h*k-h*l-k*l] += 1
        if show_lags:
            print(name,s,*n)
    total = sum(s*n for s,n in errors.items())
    check(total==expected, "Eisenstein error")
    if p==53:
        distance=affine_distance(x,y)
        check(min(nonreal)>0 and distance>0,"nonreal inequivalent rows")
        print(name,"nonreal lag counts",*nonreal,"combined",combined,"minimum affine distance",distance,
              "nonzero modular lags",modular_bad)
    if name=="structured":
        z = [y[-i % p] for i in range(p)]
        common = {i for i in range(p) if x[i]==0}
        gain = {i for i in range(p) if x[i]==1 and z[i]==2}
        loss = {i for i in range(p) if x[i]==2 and z[i]==1}
        check(common=={i for i in range(p) if z[i]==0} and
              all(A=={(-i)%p for i in A} for A in (common,gain,loss)),
              "structured witness geometry")
    if name=="modular":
        plus=(0,2,6,12,15)
        minus=(5,13,17,24,25,40,45,50)
        hx=[(sum(x[(i-j)%p] for j in minus)-sum(x[(i-j)%p] for j in plus))%3 for i in range(p)]
        check(hx==y and not modular_bad, "negative multiplier certificate")
    print(name,"triples",sorted(hist.items()),"squared residuals",sorted(errors.items()),"total",total)


def transposition_control():
    # Exhaust all full-color length-five words with an ordered 0-to-1 transposition.
    checked = 0
    for w in product(range(3),repeat=5):
        if len(set(w))<3:
            continue
        for a in range(5):
            for b in range(5):
                if w[a]!=0 or w[b]!=1:
                    continue
                z = list(w)
                z[a],z[b] = z[b],z[a]
                equal = True
                for s in range(1,5):
                    old,new = counts(w,s),counts(z,s)
                    observed = (new[1]-new[2]-old[1]+old[2])//3
                    predicted = (int(w[(a+s)%5]==2)-int(w[(a-s)%5]==2)
                                 -int(w[(b+s)%5]==2)+int(w[(b-s)%5]==2))
                    check(observed==predicted, "transposition formula")
                    equal &= observed==0
                check(not equal,"full-color transposition obstruction")
                checked += 1
    print("five-position transposition controls",checked)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lags",action="store_true")
    args=parser.parse_args()
    check_word("positive",0,*POSITIVE,args.lags)
    for name,inputs in WITNESSES.items():
        check_word(name,*inputs,args.lags)
    triples={(0,1,t) for t in (2,3,4,5,6,7,8,11,12)}
    images=set()
    for support in triples:
        orbit=set()
        for a in support:
            for b in support:
                if a!=b:
                    inverse=pow((b-a)%53,-1,53)
                    orbit.add(tuple(sorted((j-a)*inverse%53 for j in support)))
        check(not (images&orbit),"distinct affine triple classes")
        images.update(orbit)
    check(images=={(0,1,t) for t in range(2,53)},"complete affine triple classes")
    transposition_control()
