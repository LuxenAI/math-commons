"""Restartable projective covering and balanced singular-row census at period 59."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from math import comb
from pathlib import Path
import fcntl
import json
import subprocess

P = 59
SEED = (P, 0, 1, 5, 2, 11)
SITES = tuple(sorted(SEED[1:]))
ANCHOR = sum(1 << j for j in SITES)
FREE = [j for j in range(P) if j not in SITES]
LEFT = sum(1 << j for j in FREE[:27])
HERE = Path(__file__).resolve().parent


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    with path.open("rb") as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
        return h.hexdigest()


def store(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True)+"\n")
    tmp.replace(path)


def normalize(points, triple):
    # Cross-ratio sending the given three distinct points to infinity, 0, 1.
    def det(i, j):
        if i == P:
            return int(j != P)
        return -1 if j == P else i-j

    a, b, c = triple
    return {P if x == a else det(x,b)*det(c,a)*pow(det(x,a)*det(c,b),-1,P) % P
            for x in points}


def check_cover(lines):
    require(len(lines) == 9, "cover length")
    records = []
    for k in (3, 4, 5):
        block = SEED[:k+1]
        stab = sum(normalize(block,t) == set(block) for t in permutations(block,3))
        size = (P+1)*P*(P-1)//stab
        i = 3*(k-3)
        require(lines[i] == f"blocks {size}", "wrong projective orbit size")
        header = lines[i+1].split()
        require(header[:5] == ["step",str(k),"target","20","nodes"], "wrong cover step")
        nodes = list(map(int,header[5:]))
        require(len(nodes) == 21-k and nodes[0] == 1 and nodes[1] > 0
                and min(nodes) >= 0 and nodes[-1] == 0 and lines[i+2] == "covered",
                "incomplete cover or uncovered set")
        records.append(dict(width=k, blocks=size, nodes=nodes))
    return records


def control(binary):
    lines = subprocess.check_output([binary,"5","8"], text=True, close_fds=False).splitlines()
    require(len(lines) == 3 and lines[2].startswith("avoider "), "missing positive control")
    avoid = set(map(int,lines[2].split()[1:]))
    require(len(avoid) == 8 and set(SEED[:5]) <= avoid <= set(range(P+1)), "bad avoider")
    for triple in permutations(avoid,3):
        require(not set(SEED) <= normalize(avoid,triple), "false avoider")
    return sorted(avoid)


def tables():
    # Count subsets by the five parities at the anchors. Compute each contribution
    # directly from the Legendre symbol, independently of the C++ cyclic masks.
    def code(x):
        return sum(1 << i for i,j in enumerate(SITES) if pow(j-x,29,P) == 1)

    def half(points, initial):
        dp = [[0]*32 for _ in range(15)]
        dp[0][initial] = 1
        for x in points:
            c = code(x)
            for w in range(13,-1,-1):
                for s, n in enumerate(dp[w]):
                    dp[w+1][s ^ c] += n
        require(all(sum(row) == comb(27,w) for w,row in enumerate(dp)), "DP mass")
        return dp

    start = 0
    for j in SITES:
        start ^= code(j)
    a, b = half(FREE[:27],start), half(FREE[27:],0)
    return [[(a[k][s], b[14-k][s^31]) for s in range(32)] for k in range(15)]


def check_cut(path, k, counts, stream):
    tested = sum(a*b for a,b in counts)
    with path.open("rb") as f:
        for i,(a,b) in enumerate(counts):
            require(f.readline() == f"bucket {i} {a} {b}\n".encode(), "bucket mismatch")
        previous = n = 0
        for line in f:
            if line.startswith(b"cut "):
                break
            require(line.startswith(b"row "), "row syntax")
            m = int(line[4:])
            require(previous < m < 1 << P and (m & ANCHOR) == ANCHOR
                    and m.bit_count() == 19 and (m & LEFT).bit_count() == k, "row or split")
            stream.write(line[4:])
            previous = m
            n += 1
        else:
            raise ValueError("missing trailer")
        require(not f.read(1), "trailing cut data")
        fields = list(map(int,line.split()[1:]))
        require(fields[:4] == [k,comb(27,k),comb(27,14-k),tested] and len(fields) == 6
                and tested >= fields[4] >= fields[5] == n, "cut accounting")
    return dict(left=k, tested=tested, physical=fields[4], balanced=n, sha256=digest(path))


def check_expansion(path, raw):
    previous = mass = n = 0
    stabilizers = Counter()
    with path.open("rb") as f:
        for line in f:
            if line.startswith(b"complete "):
                break
            tag, m, stabilizer = line.split()
            m, stabilizer = int(m), int(stabilizer)
            require(tag == b"mask" and previous < m < 1 << P and m.bit_count() == 19
                    and stabilizer in (1,2), "invalid affine representative")
            previous = m
            stabilizers[stabilizer] += 1
            n += 1
            mass += P*((P-1)//stabilizer)
        else:
            raise ValueError("incomplete expansion")
        require(not f.read(1), "trailing expansion data")
        anchored, classes, affine, total = map(int,line.split()[1:])
        require(anchored == raw and 0 < classes <= affine == n <= 60*classes
                and total == mass, "expansion mass")
    return dict(anchored=raw, projective=classes, affine=n, labelled=mass,
                stabilizers={str(k):v for k,v in stabilizers.items()}, sha256=digest(path))


def pinned(work, binaries):
    files = [HERE/f"singular59-{name}.cpp" for name in ("cover","census")]
    pins = dict(sources=[digest(path) for path in files], binaries=[digest(x) for x in binaries])
    manifest = work/"pins.json"
    if manifest.exists():
        require(json.loads(manifest.read_text()) == pins, "census build changed")
    else:
        require(not any(work.glob("cut-*.txt")), "unattributed cuts")
        store(manifest,pins)
    return pins["sources"]


def census(cover, binary, work, cover_lines=None):
    work.mkdir(parents=True,exist_ok=True)
    with (work/"census.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        sources = pinned(work,[cover,binary])
        avoider = control(cover)
        if cover_lines is None:
            cover_lines = []
            for k in (3,4,5):
                cover_lines.extend(subprocess.check_output(
                    [cover,str(k),"20"],text=True,close_fds=False).splitlines())
        steps = check_cover(cover_lines)
        counts = tables()
        cuts = []
        with (work/"anchored.tmp").open("wb") as out:
            for k in range(15):
                path = work/f"cut-{k:02d}.txt"
                receipt = path.with_suffix(".json")
                if receipt.exists():
                    expected = json.loads(receipt.read_text())
                    require(path.exists() and digest(path) == expected["sha256"], "damaged cut")
                    record = check_cut(path,k,counts[k],out)
                    require(record == expected, "cut record changed")
                else:
                    tmp = path.with_suffix(".tmp")
                    with tmp.open("wb") as f:
                        subprocess.run([binary,"cut",str(k)],stdout=f,check=True,close_fds=False)
                    record = check_cut(tmp,k,counts[k],out)
                    tmp.replace(path)
                    store(receipt,record)
                print("cut", k, record["tested"], record["physical"], record["balanced"],flush=True)
                cuts.append(record)
        (work/"anchored.tmp").replace(work/"anchored.txt")
        unfiltered = sum(comb(27,k)*comb(27,14-k) for k in range(15))
        require(unfiltered == comb(54,14), "split coverage")
        totals = {key:sum(c[key] for c in cuts) for key in ("tested","physical","balanced")}
        with (work/"anchored.txt").open("rb") as inp, (work/"masks.tmp").open("wb") as out:
            subprocess.run([binary,"expand"],stdin=inp,stdout=out,check=True,close_fds=False)
        expansion = check_expansion(work/"masks.tmp",totals["balanced"])
        (work/"masks.tmp").replace(work/"masks.txt")
        receipt = dict(cpp_sha256=sources, avoider=avoider, cover=steps, unfiltered=unfiltered,
                       cuts=cuts, totals=totals, expansion=expansion)
        store(work/"census.json",receipt)
        print(totals,expansion,flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cover",type=Path)
    parser.add_argument("census",type=Path)
    parser.add_argument("work",type=Path)
    args = parser.parse_args()
    census(args.cover.resolve(),args.census.resolve(),args.work.resolve())
