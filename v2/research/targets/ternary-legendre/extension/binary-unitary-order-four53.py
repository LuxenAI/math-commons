"""Enumerate order-four deficient sets for the seven minimum-weight quotient orbits."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
HELPERS = runpy.run_path(str(HERE/"binary-unitary-quartic-completion53.py"))
bits, rotate = HELPERS["bits"], HELPERS["rotate"]
kernel, directed = HELPERS["kernel"], HELPERS["directed"]
P, FULL = 53, (1 << 53)-1


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sites(mask):
    return [i for i in range(P) if mask >> i & 1]


def image(m, shifts):
    out = 0
    for i in sites(m):
        out ^= shifts[i]
    return out


def supports():
    reader = runpy.run_path(str(HERE/"binary-unitary-labels.py"))
    cuts = reader["raw_cuts"](HERE/"binary-unitary-53-13.json", HERE)
    result = []
    for cut in range(13):
        for record in cuts[f"53-13-{cut}.txt"].splitlines():
            if record.startswith("unit "):
                tag, p, k, s, labels = record.split()
                need((p,k,labels) == ("53","13","0"*13), "unexpected unit labeling")
                result.append(int(s))
    need(len(result) == len(set(result)) == 7, "unit orbit census")
    return sorted(result)


def census():
    quartets = {tuple(sorted((j,23*j % P,-j % P,-23*j % P))) for j in range(1,P)}
    masks = sorted(1 | bits(j for q in qs for j in q) for qs in combinations(quartets,4))
    need(len(set(masks)) == 715 and all(a.bit_count() == 17 for a in masks), "quartet inventory")
    squares = {j*j % P for j in range(P)}
    result = {}
    for s in supports():
        points = sites(s)
        shifts = [rotate(s,i) for i in range(P)]
        need(all((s & shifts[j]).bit_count() % 2 == 0 for j in range(1,P)), "binary norm")
        stabilizer = [d for d in range(1,P) if bits(d*j % P for j in points) == s]
        weight_ok = 0
        cases = []
        for a in masks:
            b = image(a,shifts)
            if b.bit_count() != 17:
                continue
            weight_ok += 1
            if any(HELPERS["dilation"](a,d) < a for d in stabilizer):
                continue
            center = sum(sites(b))*pow(17,-1,P) % P
            moment = -sum((j-center)**2 for j in sites(b)) % P  # A's second moment is zero.
            if moment in squares:
                cases.append((a,b,moment))
        result[s] = (len(stabilizer), weight_ok, cases)
    return result


def complete(s,a,b,moment):
    shifts = [rotate(s,i) for i in range(P)]
    rank, basis = kernel((j,shifts[j] & b) for j in range(P) if not (a >> j & 1))
    images = [image(f,shifts) for f in basis]
    need(len(basis)+rank == 36 and all(not (g&b) for g in images), "incorrect kernel")
    first = both = f = g = 0
    passed = [0]*(P-1)
    pairs = []
    for i in range(1 << len(basis)):
        if i:
            j = (i & -i).bit_length()-1
            f ^= basis[j]
            g ^= images[j]
        if f.bit_count() != 18:
            continue
        first += 1
        if g.bit_count() != 18:
            continue
        both += 1
        x, y = (a,f,FULL^a^f), (b,g,FULL^b^g)
        for j in range(1,P):
            m,n = directed(x,j,P)
            r,t = directed(y,j,P)
            if m+r != 34 or n+t != 36:
                break
            passed[j-1] += 1
        else:
            need(HELPERS["literal_pair_counts"](x,y) == [[34,36,36]]*52, "invalid witness")
            pairs.append([f,g])
    return dict(s=s,a=a,b=b,moment=moment,dimension=len(basis),first=first,both=both,
                passed=passed,pairs=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", type=Path, help="create a new complete receipt")
    mode.add_argument("--replay", type=Path, help="recompute and compare every case")
    args = parser.parse_args()
    inventory = census()
    records = []
    for s,(stabilizer,weight_ok,cases) in inventory.items():
        print(s, "stabilizer", stabilizer, "output weight 17", weight_ok, "orbit cases", len(cases), flush=True)
        if args.write or args.replay:
            for a,b,moment in cases:
                records.append(complete(s,a,b,moment))
    if not (args.write or args.replay):
        return
    pins = {n: sha256((HERE/n).read_bytes()).hexdigest() for n in
            (Path(__file__).name,"binary-unitary-quartic-completion53.py","binary-unitary-53-13.json")}
    receipt = {"pins":pins,"records":records}
    if args.replay:
        need(receipt == json.loads(args.replay.read_bytes()), "receipt differs from replay")
    if args.write:
        with args.write.open("x") as out:
            json.dump(receipt,out,separators=(",",":"))
            out.write("\n")
    print(len(records), "cases;", sum(len(r["pairs"]) for r in records), "exact witnesses")


if __name__ == "__main__":
    main()
