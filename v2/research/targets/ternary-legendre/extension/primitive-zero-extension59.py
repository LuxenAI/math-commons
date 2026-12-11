"""Check the projective extension, principal sums and short-word compositions."""
from argparse import ArgumentParser
from collections import Counter
from functools import reduce
from itertools import product
from operator import xor
from pathlib import Path
import runpy

AUDIT = runpy.run_path(str(Path(__file__).with_name("primitive-distance-audit.py")))
MUL, CONJ = AUDIT["PRODUCT"], AUDIT["CONJ"]
# Reciprocal and other labelled populations from the period-59 distance audit.
BINS = {14:(5133,0), 15:(5133,30798), 16:(5133,51330),
        17:(10266,266916), 18:(61596,780216), 19:(30798,4445178)}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def principal_zero(total, p, last):
    # Puncturing a nonzero coordinate lowers the extended weight by one.
    zero = {0:1}
    for j in range(1,last+1):
        zero[j],r = divmod((p+1-j)*(total[j-1]-zero[j-1]),j)
        require(r == 0 and 0 <= zero[j] <= total[j], "invalid puncturing counts")
    return zero


def extend(d):
    p = len(d)
    word = tuple(d)+(reduce(xor,d),)
    a = {i for i,c in enumerate(word) if c & 1}
    b = {i for i,c in enumerate(word) if c & 2}
    require(len(a)%2 == len(b)%2 == 0, "odd binary plane")
    squares = {i*i%p for i in range(1,p)}
    image = {x for x in range(p) if sum((x-y)%p in squares for y in b if y != p)%2}
    if len(b-{p})%2:
        image.add(p)
    require(len(a ^ image) in (0,p+1), "projective parity rule")
    require(len({word.count(c)%4 for c in range(4)}) == 1, "composition congruence")
    return word


def small():
    p = 11
    gen = AUDIT["factor"](p)
    code = set()
    for coeff in product(range(4), repeat=6):
        d = [0]*p
        for i,u in enumerate(coeff):
            for j,v in enumerate(gen):
                d[i+j] ^= MUL[u][v]
        code.add(extend(d))
    require(len(code) == 4096, "small code dimension")
    total,zero = Counter(),Counter()
    for word in code:
        j = p-word[:-1].count(0)
        total[j] += 1
        if word[-1] == 0:
            zero[j] += 1
        translation = word[1:p]+word[:1]+word[p:]
        dilation = tuple(CONJ[word[2*i%p]] for i in range(p)) + (CONJ[word[p]],)
        inversion = (word[p],)+tuple(word[-pow(i,-1,p)%p] for i in range(1,p))+(word[0],)
        require(all(v in code for v in (translation,dilation,inversion)), "projective image")
    require(Counter(principal_zero(total,p,p)) == zero, "small puncturing recurrence")
    print("period 11: all 4096 words and three projective generators passed")


def four_sites():
    p = 59
    squares = {j*j%p for j in range(1,p)}
    hist = Counter()
    for t in range(2,p):
        b = {0,1,t}
        count = sum(sum((x-y)%p in squares for y in b)%2 for x in range(p) if x not in b)
        hist[count] += 1
    require(hist == {22:9,24:3,26:12,28:9,30:12,32:3,34:9}, "four-site histogram")
    print("period 59: outside ones for four sites",dict(sorted(hist.items())))


def totals():
    data = Counter({j:sum(masses) for j,masses in BINS.items()})
    data[0] = 1
    # Only the audited weights are needed. The recurrence through 19 uses no higher bin.
    zero = principal_zero(data,59,19)
    require([zero[j] for j in range(14,20)] == [0,15399,56463,0,646758,420906], "principal sums")
    for j in sorted(BINS):
        print("weight",j,"total",data[j],"zero",zero[j],"nonzero",data[j]-zero[j])
    return zero


def archived():
    # A second route to Z_17 = 0 uses just the six available weight-16 masks.
    base = Path(__file__).resolve().parent
    words = [[((a>>j)&1)+2*((b>>j)&1) for j in range(59)]
             for a,b in runpy.run_path(str(base/"asymmetric59-lift.py"))["MASKS"]]
    defining = AUDIT["factor"](59)
    for line in (base/"reciprocal59-code-data.txt").read_text().splitlines():
        if not line.startswith("rep 16 "):
            continue
        _,c,a,b,_ = map(int,line.split()[1:])
        half = [((a>>j)&1) + 2*((b>>j)&1) for j in range(29)]
        d = [c]+half+[CONJ[x] for x in reversed(half)]
        if AUDIT["remainder"](d,defining):
            d = [CONJ[x] for x in d]
        words.append(d)
    keys = set()
    squares = {i*i%59 for i in range(1,59)}
    mass = 0
    for d in words:
        support = [(j,c) for j,c in enumerate(d) if c]
        if len(support) != 16:
            continue
        require(sum(i for i,c in support)%59 == 0 and not AUDIT["remainder"](d,defining),
                "weight-16 representative")
        require(extend(d)[-1] == 0, "nonzero principal sum at 16")
        orbit = AUDIT["images"](support,59,squares)
        keys.add(min(orbit))
        mass += 59*len(orbit)
    require(len(keys) == 6 and mass == sum(BINS[16]), "weight-16 coverage")
    print("period 59: all six weight-16 orbits have sum zero")


def catalog(path,zero):
    require(__debug__, "enable the distance audit's assertions")
    with path.open() as stream:
        AUDIT["verify_catalog"](stream,59)
    bins,observed,profiles = Counter(),Counter(),Counter()
    for line in path.read_text().splitlines():
        if not line.startswith("orbit "):
            continue
        r = {key:int(v) for key,v in (t.split("=") for t in line.split()[1:])}
        d = [((r["a"]>>j)&1) + 2*((r["b"]>>j)&1) for j in range(59)]
        word = extend(d)
        w = r["weight"]
        bins[w,r["reciprocal"]] += r["size"]
        if word[-1] == 0:
            observed[w] += r["size"]
        if w == 17:
            counts = tuple(sorted(word.count(c) for c in (1,2,3)))
            require(word[-1] and counts in ((2,6,10),(6,6,6)), "weight-17 profile")
            profiles[counts] += r["size"]
    for j,masses in BINS.items():
        require((bins[j,1],bins[j,0]) == masses and observed[j] == zero[j], "catalog mismatch")
    print("period 59: weight-17 extended compositions",dict(sorted(profiles.items())))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--catalog59",type=Path)
    args = parser.parse_args()
    small()
    four_sites()
    archived()
    zero = totals()
    if args.catalog59 is not None:
        catalog(args.catalog59,zero)
