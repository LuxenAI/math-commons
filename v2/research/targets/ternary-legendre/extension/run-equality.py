"""Direct finite checks of the doubled-lag winding inequality and its search witnesses."""
from collections import Counter
from itertools import product
from math import comb, isqrt
from pathlib import Path
import argparse
import csv
import json


def stats(w, t, anchor):
    n=len(w)
    sec=(anchor+1)%3
    s=w.count(anchor)
    r=sum(w[i]==anchor!=w[(i+t)%n] for i in range(n))
    e=sum(w[i]==w[(i+t)%n] for i in range(n))
    f=sum(w[i]==w[(i+2*t)%n] for i in range(n))
    directed=Counter((w[(i+2*t)%n]-w[i])%3 for i in range(n))
    assert (directed[1]-directed[2])%3==0
    wind=(directed[1]-directed[2])//3
    # Winding equals anchor-to-secondary flow minus its reverse.
    flow=sum((w[i]==anchor and w[(i+2*t)%n]==sec)-(w[i]==sec and w[(i+2*t)%n]==anchor) for i in range(n))
    assert wind==flow
    slack=6*r+2*e+f-n-2*s
    ns=ng=edges=matches=mono=0
    signed=0
    for i in range(n):
        u,v,z=(w[(i+j*t)%n] for j in range(3))
        if u!=anchor==v!=z:
            ns+=1;matches+=u==z;signed+=(u==sec)-(z==sec)
        if u==anchor!=v and z==anchor:ng+=1
        if u==anchor and v!=anchor and z!=anchor:
            edges+=v==z;signed+=(v==sec)+(z==sec)-1
        if u!=anchor and v!=anchor and z==anchor:
            edges+=u==v;signed-=((u==sec)+(v==sec)-1)
        if u==v==z!=anchor:mono+=1
    assert slack==ns+2*ng+edges+matches+2*mono
    assert wind==signed
    assert abs(wind)<=slack-2*(ng+matches+mono)
    assert (slack-wind)%2==0
    return r,wind,slack


def directed(w,t):
    return Counter((w[(j+t)%len(w)]-d)%3 for j,d in enumerate(w))


def check_receipt(path):
    physical=Counter();pairs=Counter()
    for line in path.read_text().splitlines():
        parts=line.split()
        if not parts or parts[0] not in ('physical','pair'):continue
        x,y=(tuple(map(int,t)) for t in parts[1:])
        n=len(x);h=(n+1)//3
        u=stats(x,1,0);v=stats(y,1,0)
        assert len(y)==n and not any((u[1],v[1],u[2],v[2]))
        assert all(sorted(z.count(i) for i in range(3))==[h-1,h,h] for z in [x,y])
        good=True
        for t in range(1,n):
            d=directed(x,t)+directed(y,t)
            assert d[1]==d[2]
            good &= tuple(d[i] for i in range(3))==(2*h-2,2*h,2*h)
        if parts[0]=='pair':assert good;pairs[n]+=1
        else:physical[n]+=1
        if n==53:assert not good
    if not any(physical.values()) and not any(pairs.values()):
        raise ValueError("supplied receipt has no physical words to check")
    print("physical and exact rows",dict(physical),dict(pairs))


def check_census(path):
    total=zero=sharp=count=0
    first=None
    with path.open() as f:
        for line in csv.DictReader(f,delimiter="\t"):
            if line["family"]!="k-ary-legendre-pairs" or line["k"]!="3":continue
            x,y=json.loads(line["rows"]);n=len(x);count+=1
            for t in range(1,n):
                if (2*t)%n==0:continue
                rows=[[stats(w,t,c) for c in range(3)] for w in (x,y)]
                for i,j in product(range(3),repeat=2):
                    ru,w,dx=rows[0][i];rv,v,dy=rows[1][j];a=x.count(i)+y.count(j)
                    assert w==-v and dx+dy==6*(ru+rv)-2*a-4
                    assert 3*(ru+rv)>=a+2+abs(w)
                    total+=1;zero+=dx+dy==0
                    if w and dx+dy==2*abs(w):
                        sharp+=1
                        if first is None:first=(n,t,i,j,abs(w),ru+rv,a,x,y)
    assert total
    print("census pairs, strides/color choices, zero slack, nonzero sharp",count,total,zero,sharp)
    if first is not None:print("first nonzero sharp example",first)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--receipt",type=Path)
    parser.add_argument("--census",type=Path)
    args=parser.parse_args()
    for q in (32749,32003):assert all(q%d for d in range(2,isqrt(q)+1))
    for n,size,r,expected in [(53,17,4,247225),(53,17,8,888030),(59,20,4,680680),(59,20,10,690690)]:
        assert comb(size-r-1,r-1)*comb(n-size-r-1,r-1)==r*expected
    for n in range(3,8):
        for w in product(range(3),repeat=n):
            for t in range(1,n):
                if (2*t)%n:
                    # Global color rotations permute the words in this exhaustive loop.
                    stats(w,t,0)
                    if n<=5:
                        transformed=tuple(-w[-j%n]%3 for j in range(n))
                        assert directed(w,t)==directed(transformed,t)
    print("signed local slack verified on all words, lengths 3 through 7")
    if args.receipt:check_receipt(args.receipt)
    if args.census:check_census(args.census)


if __name__=="__main__":main()
