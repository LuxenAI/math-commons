"""Independently count affine orbits of 17-subsets of Z/53 and check a witness."""
from argparse import ArgumentParser
from collections import Counter
from math import comb, gcd
from pathlib import Path
import json


P = 53


def require(ok, why):
    if not ok:
        raise ValueError(why)


def counts():
    a, b = comb(26, 8), comb(13, 4)
    orbit_counts = []
    for w in (16, 17):
        # Nonzero positions form the 52 exponents of a primitive residue.
        numerator = comb(52, w) + 52 * (-1)**w
        centered, rem = divmod(numerator, P)
        require(rem == 0, "nonintegral count")
        # Independent dynamic program for centered subsets of given weight.
        dp = [[0]*P for _ in range(w+1)]
        dp[0][0] = 1
        for x in range(1, P):
            for t in range(min(x,w), 0, -1):
                dp[t] = [v + dp[t-1][(j-x) % P] for j, v in enumerate(dp[t])]
        require(dp[w][0] == centered, "centroid counts disagree")
        # Nontrivial rotations which can fix either weight have orders 2 or 4.
        fixed = sum(comb(gcd(s,52), w//(52//gcd(s,52)))
                    for s in range(1,52) if w % (52//gcd(s,52)) == 0)
        num, rem = divmod(centered + fixed, 52)
        require(rem == 0, "nonintegral orbit count")
        n2 = (a-b)//26 if w==16 else 0
        n4 = b//13 if w==16 else 0
        require(centered == 52*(num-n2-n4) + 26*n2 + 13*n4, "stabilizer mass")
        orbit_counts.append(num)
        print(f"{w} nonzero symbols: {centered} centered subsets, {num} orbits "
              f"({num-n2-n4}, {n2}, {n4} with stabilizer order 1, 2, 4)")
    fixed = comb(53,17) + 53*(a + 2*b)
    require(fixed == sum(orbit_counts)*53*52, "affine Burnside count disagrees")
    require(orbit_counts == [3760260297,7962840478], "unexpected totals")
    print(sum(orbit_counts), "affine orbits")


def witness(e, f):
    require(0 <= e < 1<<P and 0 <= f < 1<<P and not (e&f), "invalid masks")
    x = [0 if e>>j&1 else 1 if f>>j&1 else 2 for j in range(P)]
    require(Counter(x) == {0:17,1:18,2:18}, "wrong multiplicities")
    y = [x[23*j%P] for j in range(P)]
    for s in range(1,P):
        cnt = Counter((z[j]-z[(j+s)%P])%3 for z in (x,y) for j in range(P))
        require(cnt == {0:34,1:36,2:36}, f"bad shift {s}, counts {cnt}")
    print("verified all 52 shifts", "".join(map(str,x)), "".join(map(str,y)))


def checkpoints(paths, complete):
    totals = Counter()
    covered = set()
    ncuts = 8799
    expected_shards = len(paths)
    for path in paths:
        lines = path.read_bytes().splitlines()
        require(len(lines)==3, "checkpoint requires three lines")
        h=14695981039346656037
        for byte in lines[0]+b"\n"+lines[1]:
            h=((h^byte)*1099511628211)%(1<<64)
        require(h==int(lines[2]), "checkpoint checksum")
        header=lines[0].decode("ascii").split()
        require(header[:6]==["affine53-orbits-v1","3","16","-1","0",str(ncuts)]
                and len(header)==8, "wrong scan or range")
        shard, n = map(int,header[6:])
        require(n==expected_shards and 0<=shard<n and shard not in covered,
                "missing or repeated shard")
        covered.add(shard)
        values=list(map(int,lines[1].split()))
        keys="next cuts joined reps centered sumhash xorhash first_e first_f inputs consistent linear odd weight real affine".split()
        require(len(values)==len(keys) and all(0<=v<1<<64 for v in values), "invalid counters")
        x=dict(zip(keys,values))
        require(0<=x["next"]<=ncuts and (not complete or x["next"]==ncuts),"incomplete shard")
        require(x["cuts"]==len(range(shard,x["next"],n)) and x["inputs"]==x["reps"]
                and x["joined"]>=x["reps"] and x["reps"]<=x["centered"]<=52*x["reps"]
                and x["consistent"]<=x["reps"] and x["consistent"]<=x["linear"]
                and x["linear"]>=x["odd"]>=x["weight"]>=x["real"]>=x["affine"],
                "inconsistent cut or word counters")
        if x["affine"]:
            witness(x["first_e"],x["first_f"])
        else:
            require(x["first_e"]==x["first_f"]==0, "unaccounted candidate")
        for key in ["cuts","joined","reps","centered","consistent","linear","odd","weight","real","affine"]:
            totals[key]+=x[key]
        totals["sumhash"]=(totals["sumhash"]+x["sumhash"])%(1<<64)
        totals["xorhash"]^=x["xorhash"]
    require(len(covered)==expected_shards and covered, "no completed input")
    if complete:
        counts()
        require(totals["cuts"]==ncuts and totals["reps"]==11723100775
                and totals["centered"]==609599676595,"whole-scan coverage disagrees")
    print("complete" if complete else "progress",json.dumps(totals,sort_keys=True))
    return dict(totals)


def receipt():
    from hashlib import sha256
    from tempfile import TemporaryDirectory
    record=json.loads(Path(__file__).with_name("affine53-word-receipt.json").read_text())
    require(record["commit"]=="cb168eb75521b1b75584993ddbaa9e7fae3a7b04"
            and len(record["shards"])==8,"wrong source or shard count")
    with TemporaryDirectory() as temp:
        paths=[]
        for j in range(8):
            row=record["shards"][str(j)]
            raw=("\n".join(row["checkpoint"])+"\n").encode("ascii")
            require(sha256(raw).hexdigest()==row["sha256"],"shard SHA-256 mismatch")
            path=Path(temp)/str(j);path.write_bytes(raw);paths.append(path)
        got=checkpoints(paths,True)
    require(got==record["totals"] and got["affine"]==0 and got["real"]==369730
            and record["real_reflection_centered"]==369655 and record["real_asymmetric"]==75,
            "receipt mismatch")
    print("eight pinned shards verified")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--word", nargs=2, type=int, metavar=("E","F"),
                        help="check a candidate from its decimal bit masks")
    g=parser.add_mutually_exclusive_group()
    g.add_argument("--receipt",action="store_true",help="verify the eight deposited terminal checkpoints")
    g.add_argument("--complete",nargs="+",type=Path,help="require a fully covered set of default-cut solve shards")
    g.add_argument("--progress",nargs="+",type=Path,help="inspect incomplete default-cut solve shards")
    args=parser.parse_args()
    if args.word is not None:
        require(not (args.complete or args.progress or args.receipt),"pick one operation")
        witness(*args.word)
    elif args.receipt:
        receipt()
    elif args.complete or args.progress:
        checkpoints(args.complete or args.progress,bool(args.complete))
    else:
        counts()
