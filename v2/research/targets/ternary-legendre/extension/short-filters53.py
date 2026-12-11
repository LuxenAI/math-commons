"""Check short-filters53.cpp receipts using literal cyclic correlations and orbit expansion.

python3 -IB short-filters53.py --pairs PAIRS --norm NORM
PAIRS is the output of 'pairs --list'; NORM is the output of 'norm'.
"""
from argparse import ArgumentParser
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
from math import comb

P = 53
MASK = (1 << P) - 1
EXPECTED = {
    (6, 6): (2, 4, 2), (5, 7): (5, 10, 10), (6, 7): (4, 8, 8),
    (7, 7): (54, 108, 54), (4, 8): (2, 4, 4), (5, 8): (4, 8, 8),
    (6, 8): (68, 138, 138), (3, 9): (1, 1, 1),
}
FILTER_DIGEST = "59b67bc2cfa3587fbd38e2f60c0bc13c45f90416d42eee1a4e7abf593c5fb491"
NORM_DIGEST = "2f0bc2ea98e414038243053294849ccea5b50a301eea54e8f41f4d1f6b6c9652"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digits(w):
    a, b = w
    check(0 <= a <= MASK and 0 <= b <= MASK and not (a & b), "invalid masks")
    return [((a >> i) & 1) - ((b >> i) & 1) for i in range(P)]


def coefficients(w):
    d = digits(w)
    return [sum(x*d[(i+s) % P] for i,x in enumerate(d)) % 3 for s in range(P)]


def masks(d):
    return tuple(sum(1 << i for i,x in enumerate(d) if x == sign) for sign in (1, -1))


def rotate(x, s):
    return ((x << s) & MASK) | (x >> (P-s))


@lru_cache(None)
def affine_images(w):
    d = digits(w)
    images = []
    for u in range(1, P):
        a, b = masks([d[u*i % P] for i in range(P)])
        images.append(min(tuple(sorted((rotate(a,s), rotate(b,s)))) for s in range(P)))
    return images


def canonical_pair(a, b):
    return min(zip(affine_images(a), affine_images(b)))


def weight(w):
    return bin(w[0] | w[1]).count("1")


def affine_support_count(weight):
    """Burnside count of proper nonempty support sets under AGL(1,53)."""
    fixed_sum = comb(P,weight)
    for d in range(2,P):
        order = next(k for k in range(2,P) if pow(d,k,P)==1)
        cycles = (P-1)//order
        for fixed_point in (0,1):
            k, rem = divmod(weight-fixed_point,order)
            if rem==0 and 0 <= k <= cycles:
                fixed_sum += P*comb(cycles,k)
    count, rem = divmod(fixed_sum,P*(P-1))
    check(rem==0,"Burnside average")
    return count


def check_pairs(path, boundary_path=None):
    records, summaries = defaultdict(set), {}
    shape_rows = set()
    line_hash = sha256()
    for line in path.read_text(encoding="ascii").splitlines():
        fields = line.split()
        if fields[0] == "weight" and int(fields[1]) <= 8:
            n, shapes, signs = map(int,(fields[1],fields[3],fields[6]))
            check(n not in shape_rows and shapes==affine_support_count(n) and
                  signs==shapes*2**(n-1), "affine support coverage")
            shape_rows.add(n)
        if fields[0] == "pair":
            s,t = map(int, fields[1:3])
            check((s,t) not in summaries, "repeated summary")
            summaries[s,t] = tuple(int(fields[i]) for i in (6,9,12))
        if fields[0] != "filter":
            continue
        line_hash.update((line+"\n").encode("ascii"))
        s,t,a1,a2,b1,b2 = map(int, fields[1:])
        a,b = (a1,a2), (b1,b2)
        check((weight(a),weight(b)) == (s,t), "wrong weights")
        ac,bc = coefficients(a), coefficients(b)
        check(all((x+y-s-t) % 3 == 0 for x,y in zip(ac,bc)), "failed literal relation")
        check(canonical_pair(a,b) == (a,b) and (a,b) not in records[s,t], "pair class representative")
        records[s,t].add((a,b))
    ranges = [(s,t) for t in range(1,11) for s in range(1,(t if t<=7 else 6 if t==8 else 12-t)+1)]
    check(set(summaries) == set(ranges) and shape_rows==set(range(1,9)), "weight coverage")
    for s,t in ranges:
        expected = EXPECTED.get((s,t),(0,0,0))
        check(summaries[s,t]==expected and len(records[s,t])==expected[1], "row count")
        unordered = {min((a,b),canonical_pair(b,a)) if s==t else (a,b) for a,b in records[s,t]}
        check(len(unordered)==expected[2], "exchange count")
    check(line_hash.hexdigest()==FILTER_DIGEST, "representative digest")
    print("verified",sum(map(len,records.values())),"ordered pair classes")
    if boundary_path:
        boundary = []
        for s,t in ranges:
            if s+t != 12:
                continue
            for a,b in sorted(records[s,t]):
                if s==t and (a,b)>canonical_pair(b,a):
                    continue
                boundary.append(dict(weights=[s,t], plus_A=a[0], minus_A=a[1],
                                     plus_B=b[0], minus_B=b[1], A=digits(a), B=digits(b)))
        check(len(boundary)==17, "total-weight-12 boundary size")
        boundary_path.write_text(json.dumps(boundary,indent=1)+"\n", encoding="ascii")



def check_norm(path):
    lines = [s.split() for s in path.read_text(encoding="ascii").splitlines()]
    order = 3**26+1
    head = lines[0]
    check([int(head[i]) for i in (2,4,6,8)] == [461151280,3*order,13,1], "norm summary")
    check(lines[1] == ["leader","36933","1162183841030176","quotient","hits","1"], "minimum class")
    w = (36933,1162183841030176)
    check(weight(w)==13 and coefficients(w)==[1]+[2]*52 and min(affine_images(w))==w, "literal minimizer")
    orbit = set()
    d = digits(w)
    for u in range(1,P):
        a,b = masks([d[u*i % P] for i in range(P)])
        for s in range(P):
            v = (rotate(a,s),rotate(b,s))
            orbit.update((v,v[::-1]))
    hist = {int(v[1]):int(v[5]) for v in lines[2:]}
    check(min(hist)==13 and hist[13]==len(orbit)==5512, "minimum count")
    check(all(w%3!=2 for w in hist) and sum(hist.values())==3*order and
          sum(w*n for w,n in hist.items())==106*order, "lift mass and first moment")
    check(sha256(path.read_bytes()).hexdigest()==NORM_DIGEST, "weight enumerator digest")
    print("verified weight 13, one orbit,",len(orbit),"labeled minimizers")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=Path)
    parser.add_argument("--norm", type=Path)
    parser.add_argument("--boundary", type=Path, help="export the 17 unordered boundary representatives to JSON")
    args = parser.parse_args()
    if args.boundary and not args.pairs:
        parser.error("--boundary requires --pairs")
    if not args.pairs and not args.norm:
        parser.error("supply --pairs, --norm, or both")
    if args.pairs:
        check_pairs(args.pairs,args.boundary)
    if args.norm:
        check_norm(args.norm)
