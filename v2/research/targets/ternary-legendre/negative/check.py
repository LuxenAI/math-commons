"""Check all minimum-defect examples. Optionally check every census parent."""

import argparse
import hashlib
import math
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

# First exceptional lag, absolute discrepancy, normalized exponent words.
WITNESSES = [
    (3, 3, "01012220221001222112221101100001001211020212120021",
           "11111001012012211220220011022021212201022101020020"),
    (5, 3, "12001111222221021201010202100002011221122101201002",
           "10022001022122020021202002121012112011110001221121"),
    (1, 6, "20012221002110012011111100021202022021102122020121",
           "11101202012200111012222012102200200100122121021210"),
    (5, 6, "22101211200100002200111022212100000122212211121201",
           "21200210120211122102102212002202010201111202011010"),
]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def discrepancies(words):
    n = len(words[0])
    result = [(0, 0)]
    for lag in range(1, n):
        count = [0, 0, 0]
        for w in words:
            for j, c in enumerate(w):
                count[(c - w[(j + lag) % n]) % 3] += 1
        result.append((count[0] - count[2] + 2, count[1] - count[2]))
    return result


def witnesses():
    small = discrepancies([[int(c) for c in w] for w in ("20221011", "01221210")])
    check(sum(x*x - x*y + y*y for x, y in small) == 27, "bad midpoint example")
    hits = {3: set(), 6: set()}
    for lag, size, a, b in WITNESSES:
        for w in (a, b):
            check(len(w) == 50 and [w.count(c) for c in "012"] == [16, 17, 17],
                  "bad inventory")
        for u in range(1, 50):
            if math.gcd(u, 50) != 1:
                continue
            r = discrepancies([[int(w[(u*j) % 50]) for j in range(50)] for w in (a, b)])
            s = next(i for i in range(1, 13) if (u*i) % 25 in {lag, 25-lag})
            for t, (x, y) in enumerate(r):
                expected = size**2 if t % 25 in {s, 25-s} else 0
                check(x*x - x*y + y*y == expected, "bad defect")
                check(x % size == y % size == 0, "bad congruence")
                check(r[(t+25) % 50] == (-x, -y), "bad fold")
            hits[size].add(s)
    for size, lags in hits.items():
        check(lags == set(range(1, 13)), "incomplete orbit coverage")
        print(f"Energy {4*size**2}, all 12 possible exceptional lag classes verified")


def replay(archive):
    with ZipFile(archive) as z:
        path = "census/50/parity/parents.bin"
        check(z.getinfo(path).file_size == 17 * 1641451, "wrong record count")
        data = z.read(path)
    digest = "55abd1a8027d11d06ca09ab4f7d85b1442561f7c0dca50e61924091458d062bc"
    check(hashlib.sha256(data).hexdigest() == digest, "wrong parent stream")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "lift50"
        src = Path(__file__).resolve().with_name("lift50.cpp")
        subprocess.run(["c++", "-std=c++17", "-O3", str(src), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], input=data, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplement", type=Path, help="Blackthorn's supplementary ZIP")
    args = parser.parse_args()
    witnesses()
    if args.supplement:
        replay(args.supplement)
