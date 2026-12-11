"""Recover the full extended weight-18 layer at 59 from six projective orbits."""
from argparse import ArgumentParser
from collections import Counter
from math import comb
from pathlib import Path
import runpy

EXT = runpy.run_path(str(Path(__file__).with_name("primitive-zero-extension59.py")))
AUDIT, require = EXT["AUDIT"], EXT["require"]
P = 59
SQUARES = {j*j%P for j in range(1,P)}
SEEDS = (
    (25274937,146508824915378697),
    (403899337,288247968609928837),
    (2853218864,18017718695403552),
    (2857644416,153263125424320772),
    (52078098468,72102141442414596),
    (71407272624,3377981067395616),
)


def digits(a,b):
    return [((a>>j)&1)+2*((b>>j)&1) for j in range(P)]


def puncture(word,t):
    if t == P:
        return list(word[:P])
    # The determinant-one map x -> -1/(x-t) sends t to infinity.
    return [word[P]]+[word[(t-pow(j,-1,P))%P] for j in range(1,P)]


def orbit(seed,defining):
    d = digits(*seed)
    require(not AUDIT["remainder"](d,defining), "seed outside code")
    word = EXT["extend"](d)
    require(word[-1] and [word.count(c) for c in range(4)] == [42,6,6,6], "seed profile")
    multiplicity = Counter()
    classes = {}
    for t in range(P+1):
        u = puncture(word,t)
        require(not AUDIT["remainder"](u,defining) and EXT["extend"](u)[-1] == word[t],
                "punctured word or appended value")
        support = [(j,c) for j,c in enumerate(u) if c]
        w = len(support)
        require(w == 18-int(word[t] != 0), "punctured weight")
        centroid = sum(j for j,c in support)*pow(w,-1,P)%P
        centered = [((j-centroid)%P,c) for j,c in support]
        images = AUDIT["images"](centered,P,SQUARES)
        key = min(images)
        require(len(images) in (87,174), "affine orbit size")
        value = (w,P*len(images))
        require(classes.setdefault(key,value) == value, "inconsistent class")
        multiplicity[key] += 1
    require(seed == min(k for k,(w,n) in classes.items() if w == 17), "seed convention")
    # For each resulting affine class the number of punctures is proportional to its size.
    mass = sum(n for w,n in classes.values())
    require(all(multiplicity[k]*mass == 60*n for k,(w,n) in classes.items()), "puncture mass")
    return classes


def recover(verbose=False):
    defining = AUDIT["factor"](P)
    classes = {}
    for seed in SEEDS:
        group = orbit(seed,defining)
        require(classes.keys().isdisjoint(group), "repeated projective orbit")
        classes.update(group)
        if verbose:
            count = Counter(group.values())
            print("seed",*seed,"classes",*[count[w,n] for w in (17,18) for n in (5133,10266)],
                  "mass",sum(n for w,n in group.values()))
    require(Counter(classes.values()) == {(17,5133):2, (17,10266):26, (18,5133):10, (18,10266):58},
            "class counts")
    require(sum(n for w,n in classes.values() if w==17) == sum(EXT["BINS"][17]), "weight-17 mass")
    require(sum(n for w,n in classes.values() if w==18) == 646758, "weight-18 mass")
    return classes


def check_catalog(path,classes):
    require(__debug__, "enable polynomial checks")
    with path.open() as f:
        AUDIT["verify_catalog"](f,P)
    observed = {}
    for line in path.read_text().splitlines():
        if not line.startswith("orbit "):
            continue
        row = {k:int(v) for k,v in (s.split("=") for s in line.split()[1:])}
        key = row["a"],row["b"]
        if row["weight"] + int(EXT["extend"](digits(*key))[-1] != 0) == 18:
            observed[key] = (row["weight"],row["size"])
    require(observed == classes, "extended classes differ from radius-seven catalog")
    print("all 96 punctured classes agree with the radius-seven catalog")


def orientations():
    at17 = sum(comb(6,k)**2*comb(5,k-1) for k in range(1,7))
    at18 = sum(comb(6,k)**3 for k in range(7))
    require(2*at17 == at18 == 15184, "orientation count")
    # Literal check of the 2^17 choices up to exchanging the rows.
    # Digits 0,1,2 denote the three physical colors. Positions in the mask
    # describe the missing color, with color 2 missing on only five sites.
    valid = 0
    for signs in range(0,1<<17,2):
        negative = [(signs>>i & 63).bit_count() for i in (0,6,12)]
        positive = [n-b for n,b in zip((6,6,5),negative)]
        x = [positive[j-1]+negative[j-2] for j in range(3)]
        y = [negative[j-1]+positive[j-2] for j in range(3)]
        if sorted(a-b for a,b in zip(x,y)) == [-1,0,1]:
            require(x[2] == y[2] == 6 and sorted(x) == sorted(y) == [5,6,6], "changed totals")
            valid += 1
    require(valid == at17, "literal signs")
    print("balanced orientations per weight-17 shape",at17,"across 26 asymmetric shapes",26*at17)


def ranks(classes):
    lift = runpy.run_path(str(Path(__file__).with_name("asymmetric59-lift.py")))
    field = lift["Field"](P)
    histogram = Counter()
    for key,(weight,mass) in classes.items():
        if weight != 17 or mass != 10266:
            continue
        layout = lift["Layout"](field,key)
        supported = [field.evaluate(lift["planes"]([c if i == j else -1 for i in range(P)]),1)
                     for j,c in enumerate(layout.m) if c >= 0]
        require(lift["LinearMap"](supported).reduce(layout.half)[1] != 0, "zero norm source")
        require(len(layout.columns) == 84, "wrong number of binary unknowns")
        histogram[len(layout.system.pivots)] += 1
    require(histogram == {83:12,84:14}, "completion ranks")
    print("asymmetric weight-17 completion ranks",dict(sorted(histogram.items())))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--catalog59",type=Path)
    args = parser.parse_args()
    classes = recover(True)
    orientations()
    ranks(classes)
    if args.catalog59:
        check_catalog(args.catalog59,classes)
