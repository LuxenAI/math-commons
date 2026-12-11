"""Check the centered inventory and one full subset join per support."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from itertools import combinations
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
RUN = runpy.run_path(str(HERE/"binary-unitary-majority-reflected53.py"))
CHECK = runpy.run_path(str(HERE/"binary-unitary-order-four53-control.py"))
P, FULL = 53, (1<<53)-1


def rotate(x,s):
    return ((x<<s)&FULL) | (x>>(P-s))


def dilate(x,d):
    return sum(1<<(i*d%P) for i in range(P) if x>>i&1)


def split_inventory(s,rows):
    stab = [d for d in range(1,P) if dilate(s,d)==s]
    expected = {}
    for a,b in rows:
        for d in stab:
            aa = dilate(a,d) if d!=1 else a
            bb = dilate(b,d) if d!=1 else b
            assert aa>=a and aa not in expected
            expected[aa]=bb
    pairs = {j: (1<<j)|(1<<(P-j)) for j in range(1,27)}
    images = {j:rotate(s,j)^rotate(s,P-j) for j in pairs}
    def half(lo,hi,k):
        for subset in combinations(range(lo,hi),k):
            a=b=0
            for j in subset:
                a |= pairs[j]
                b ^= images[j]
            yield a,b
    total=accepted=0
    for k in range(10):
        left=list(half(1,14,k))
        right=list(half(14,27,9-k))
        total += len(left)*len(right)
        for a1,b1 in left:
            for a2,b2 in right:
                b=b1^b2
                if b.bit_count()==18:
                    accepted += 1
                    assert expected.pop(a1|a2)==b
    assert not expected and total==3124550
    return accepted


def control(binary,s,a,b,receipt_counts=None):
    packet=subprocess.check_output([binary,"stream"],input=f"{s} {a}\n",text=True)
    tail,pairs = RUN["parse"]((s,a,b),packet.splitlines())
    expected=tail+[0]*(55-len(tail))
    literal_failures=Counter()
    if receipt_counts is not None:
        assert tail==receipt_counts and not pairs
        failed_lag=len(tail)-2
    free=[i for i in range(P) if not a>>i&1]
    left=defaultdict(list)
    for f,g in CHECK["halves"](free[:17],s):
        left[g&b].append((f,g))
    totals=[0]*55
    actual_pairs=[]
    for f2,g2 in CHECK["halves"](free[17:],s):
        for f1,g1 in left.get(g2&b,()):
            totals[0]+=1
            f,g=f1|f2,g1^g2
            if f.bit_count()!=17:
                continue
            totals[1]+=1
            if g.bit_count()!=17:
                continue
            totals[2]+=1
            x,y=(a,f,FULL^a^f),(b,g,FULL^b^g)
            for j in range(1,P):
                m,n=CHECK["lag"](x,j)
                r,t=CHECK["lag"](y,j)
                if receipt_counts is not None and j==failed_lag:
                    actual=CHECK["LITERAL"](x,y)
                    assert actual[:j-1]==[[34,36,36]]*(j-1)
                    assert actual[j-1]==[m+r,n+t,106-m-r-n-t] and actual[j-1]!=[34,36,36]
                    literal_failures[tuple(actual[j-1])]+=1
                if (m+r,n+t)!=(34,36):
                    break
                totals[j+2]+=1
            else:
                assert CHECK["LITERAL"](x,y)==[[34,36,36]]*52
                actual_pairs.append([f,g])
    assert totals==expected and sorted(actual_pairs)==sorted(pairs)
    if receipt_counts is not None:
        assert sum(literal_failures.values())==receipt_counts[-1]
        print(s,a,"lag",failed_lag,"literal failures",dict(literal_failures))
    return totals


def main():
    if not __debug__:
        raise ValueError("enable assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary",type=Path)
    parser.add_argument("--finalists",type=Path,help="independently replay all deepest cases in the receipt")
    args=parser.parse_args()
    binary=args.binary.resolve()
    ordered=RUN["inventory"](binary)
    if args.finalists:
        receipt=json.loads(gzip.decompress(args.finalists.read_bytes()))
        assert receipt["header"]==RUN["metadata"]()
        results=receipt["results"]
        maximum=max(map(len,results))
        for (s,a,b),record in zip(ordered,results,strict=True):
            if len(record)==maximum:
                control(binary,s,a,b,record)
        return
    groups=defaultdict(list)
    for s,a,b in ordered:
        groups[s].append((a,b))
    for s,rows in groups.items():
        n=split_inventory(s,rows)
        a,b=rows[len(rows)//2]
        counts=control(binary,s,a,b)
        print(s,n,"raw",len(rows),"canonical; independent case",a,counts[:7],flush=True)


if __name__=="__main__":
    main()
