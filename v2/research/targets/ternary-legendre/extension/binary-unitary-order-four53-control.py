"""Check the case receipts with a direct split into two sets of 18 free sites."""
from collections import defaultdict
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
P = 53
FULL = (1 << P)-1
LITERAL = runpy.run_path(str(HERE/"binary-unitary-quartic-completion53.py"))["literal_pair_counts"]


def halves(free, s):
    images = [sum(1<<i for i in range(P) if s >> ((i-j) % P) & 1) for j in free]
    f = g = 0
    for n in range(1<<len(free)):
        if n:
            k = (n & -n).bit_length()-1
            f ^= 1<<free[k]
            g ^= images[k]
        yield f,g


def lag(row, j):
    cuts = [((x & ((1<<j)-1)) << (P-j)) | (x >> j) for x in row]
    return [sum((x & cuts[(i+d)%3]).bit_count() for i,x in enumerate(row)) for d in (0,1)]


def control(record):
    a,b,s = (record[k] for k in ("a","b","s"))
    free = [i for i in range(P) if not (a>>i)&1]
    left = defaultdict(list)
    for f,g in halves(free[:18],s):
        left[g&b].append((f,g))
    visited = first = both = literal = 0
    passed = [0]*(P-1)
    targets = [j+1 for j,count in enumerate(record["passed"]) if count]
    final_test = min(P-1,max(targets,default=0)+1)
    for u,v in halves(free[18:],s):
        for f,g in left.get(v&b,()):
            visited += 1
            f |= u
            if f.bit_count()!=18:
                continue
            first += 1
            g ^= v
            if g.bit_count()!=18:
                continue
            both += 1
            x,y = (a,f,FULL^a^f),(b,g,FULL^b^g)
            for j in range(1,P):
                m,n = lag(x,j)
                r,t = lag(y,j)
                if j == final_test:
                    actual = LITERAL(x,y)
                    assert actual[:j-1] == [[34,36,36]]*(j-1)
                    assert actual[j-1] == [m+r,n+t,106-m-r-n-t]
                    literal += 1
                if (m+r,n+t)!=(34,36):
                    break
                passed[j-1] += 1
    assert [visited,first,both,*passed] == [1<<record["dimension"],record["first"],
                                             record["both"],*record["passed"]]
    return literal


def main():
    if not __debug__:
        raise ValueError("run with assertions enabled")
    records = json.loads((HERE/"binary-unitary-order-four53.json").read_bytes())["records"]
    assert len(records) == 29 and len({(r["s"],r["a"]) for r in records}) == 29
    literal = sum(control(r) for r in records)
    print("All 29 direct subset joins agree;",literal,"final candidates checked by literal digits")


if __name__ == "__main__":
    main()
