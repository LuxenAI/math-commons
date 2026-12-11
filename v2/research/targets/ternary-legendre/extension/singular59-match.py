"""Compare all singular rows after fixing the relative multiplier by overlap parity."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import runpy

P = 59
LAGS = [pow(2,j,P) for j in range(29)]
FULL = (1 << P)-1
Q = {j*j % P for j in range(1,P)}
COLUMNS = [sum(1 << j for j in range(P) if (j-i)%P in Q) for i in range(P)]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def colors(a):
    b = FULL
    bits = a
    while bits:
        low = bits & -bits
        b ^= COLUMNS[low.bit_length()-1]
        bits ^= low
    require((a & b) == 0 and a.bit_count() == 19 and b.bit_count() == 20, "invalid partition")
    return a,b,FULL^a^b


def word(a):
    masks = colors(a)
    return tuple(next(c for c,m in enumerate(masks) if m >> i & 1) for i in range(P))


def overlap(mask, d):
    return (mask & ((mask << d) | (mask >> (P-d)))).bit_count()


def align(a):
    a,b,c = colors(a)
    aa = [overlap(a,d) for d in LAGS]
    eq = bytes(t + overlap(b,d) + overlap(c,d) for t,d in zip(aa,LAGS))
    norm = bytes(t & 1 for t in aa)
    require(norm == bytes(t & 1 for t in eq), "agreement parity")
    require(len(set(norm)) == 2, "degenerate norm")
    best = min(norm[j:]+norm[:j] for j in range(29))
    offset = (norm+norm).index(best)
    return best, (a,offset,eq[offset:]+eq[:offset])


def compare(stream):
    groups = {}
    rows = 0
    for line in stream:
        if line.startswith(b"complete "):
            break
        tag, mask, _ = line.split()
        require(tag == b"mask", "mask line")
        norm, row = align(int(mask))
        groups.setdefault(norm,[]).append(row)
        rows += 1
    sizes = Counter(len(g) for g in groups.values())
    prefix = [0]*30
    full = []
    for group in groups.values():
        for i,(a,u,x) in enumerate(group):
            for j in range(i+1):
                b,v,y = group[j]
                for k in range(29):
                    if x[k] + y[k] != 38:
                        prefix[k] += 1
                        break
                else:
                    prefix[29] += 1
                    full.append((a,b,pow(2,u-v,P)))
    for i in reversed(range(29)):
        prefix[i] += prefix[i+1]
    require(prefix[0] == sum(n*t*(t+1)//2 for t,n in sizes.items()), "pair accounting")
    result = dict(rows=rows, norm_orbits=len(groups), groups_by_size={str(t):n for t,n in sizes.items()},
                  matched_through=prefix)
    return result,full


def inspect(candidate):
    a,b,d = candidate
    x,y = word(a),word(b)
    z = tuple(((1 if d in Q else -1) * y[i*pow(d,-1,P)%P])%3 for i in range(P))
    passes = True
    for t in range(1,P):
        counts = Counter((w[(i+t)%P]-w[i])%3 for w in (x,z) for i in range(P))
        require(counts[0] == 38, "bad relative alignment")
        if counts[1] != 40 or counts[2] != 40:
            passes = False
    return dict(a=a,b=b,d=d,exact=passes,x="".join(map(str,x)),y="".join(map(str,z)))


def main(work):
    check = runpy.run_path(str(Path(__file__).with_name("singular59-census.py")))
    coverage = json.loads((work/"census.json").read_text())
    path = work/"masks.txt"
    require(check["check_expansion"](path,coverage["totals"]["balanced"]) == coverage["expansion"],
            "census receipt mismatch")
    with path.open("rb") as stream:
        result, candidates = compare(stream)
    require(result["rows"] == coverage["expansion"]["affine"], "missing representatives")
    result["masks_sha256"] = coverage["expansion"]["sha256"]
    result["candidates"] = []
    for candidate in candidates:
        record = inspect(candidate)
        result["candidates"].append(record)
        if record["exact"]:
            check["store"](work/"witness.json",record)
            raise ValueError("exact pair, pause for literal verification")
    check["store"](work/"match.json",result)
    print(result)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    main(parser.parse_args().work)
