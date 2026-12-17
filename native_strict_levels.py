"""Exact first version reductions by cells plus mode repeats in strict native QR."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from csv import writer
from hashlib import sha256
from math import prod
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from itertools import groupby,product
from pathlib import Path
from zipfile import ZipFile

from native_strict_length import verify_input
from native_strict_repeats import ROOT,strict,distances,OUT
from native_strict_sum import graph
from native_strict_ten import aligned
from optimize import capacity


STATES=OUT/'native-strict-levels.txt'
TABLE=OUT/'native-strict-levels.csv'
ARCHIVE=OUT/'native-strict-levels.zip'
DIGEST='a3071933622445dcd5a7abd791e486898d180bf37bc88dc8a64db0c3ac043a3f'


def recover(rows,replay):
    if replay:
        data=STATES.read_bytes()
    else:
        with TemporaryDirectory() as tmp:
            exe,dest=Path(tmp)/'cover',Path(tmp)/'states'
            run(['g++','-O3','-std=c++17',ROOT/'native_strict_levels.cpp','-o',exe],check=True)
            raw=''.join(f'{p} {c} {r} {x} {y} {e} {m}\n'
                        for p,c,r,x,y,(_,e,m,_) in rows)
            log=check_output([exe,dest],text=True,input=raw)
            print(log,end='',flush=True)
            data=dest.read_bytes()
    assert sha256(data).hexdigest()==DIGEST
    if not replay:
        STATES.write_bytes(data)
    states={tuple(map(int,s.split())) for s in data.splitlines()}
    assert len(states)==231 and max(map(len,states))==3
    print('Residuals',len(states),'SHA256',DIGEST)
    return states


def isolated(rows,allowed):
    """Minimize independently of the subsequent counting sweep."""
    size,end,edges=graph(rows,allowed)
    b,_=distances(size,end,edges,lambda t:t[2],True)
    adj=defaultdict(list)
    for u,v,c,y,cell in edges:
        adj[u].append((v,c,y-2*(y!=13),cell))
    print('Price states',size,'edges',len(edges))
    assert (size,len(edges),b[0])==(611,1683,101)
    layer={(0,0):(0,())}
    for n in range(1,104):
        nxt={}
        for (u,t),(p,path) in layer.items():
            for v,c,y,cell in adj[u]:
                if b[v]+c+t>103:
                    continue
                key=v,c+t
                price=p+y
                if key not in nxt or nxt[key][0]>price:
                    nxt[key]=price,path+(cell,)
        layer=nxt
        for (v,t),(price,walk) in layer.items():
            if v==end:
                assert t in (101,103)
                assert walk[0][2]==walk[-1][2]==13
                yield t,n,price,walk


def plans(shifts):
    """Append explicit ordinary cells in every exterior mode pattern."""
    result={}
    ordinary=(('漢',20,8,bytes.fromhex('8abf')),('汉',29,13,bytes.fromhex('baba')))
    for t,n,price,walk in shifts:
        for z in range(105-t):
            for extra in product(ordinary,repeat=z):
                for i in range(z+1):
                    left,right=extra[:i],extra[i:]
                    path=left+walk+right
                    runs=[m for m,_ in groupby(path,key=lambda row:row[2])]
                    d=n+z-len(runs)
                    if n+z+d>104:
                        continue
                    delta=runs.count(13)-runs.count(8)
                    p=price+13*z+sum(26+4*(m==13) for side in (left,right)
                                     for m,_ in groupby(side,key=lambda row:row[2]))
                    key=n+z,d,delta
                    if key not in result or p<result[key][0]:
                        result[key]=p,path
    return result


def candidates(items):
    assert 43*104<=capacity(26,'H')
    table=defaultdict(list)
    for (n,d,delta),(y,path) in items.items():
        assert y-3*n>capacity(9,'L')
        x=aligned(n,d,delta,10)
        for e in 'LMQH':
            for v in range(10,26):
                if y<=capacity(v,e)<x:
                    assert capacity(v-1,e)<y and x<=capacity(v+1,e)
                    table[e].append((n+d,n,d,delta,x,y,v+1,path))
    return table


def histogram(rows,states):
    size,end,edges=graph(rows,states)
    adj=defaultdict(list)
    b,_=distances(size,end,edges,lambda t:t[2],True)
    for u,v,c,y,(z,e,m,w) in edges:
        adj[u].append((v,c,y-2*(y!=13),(z,m,w)))
    # Every input letter specifies the native mode through (text,bytes).
    # The previous mode is therefore common to all alternatives in S.
    result=Counter()
    layer=Counter({(0,((0,0),)):1})
    seen=0
    for n in range(1,104):
        nxt=Counter()
        for (t,S),count in layer.items():
            follow=defaultdict(dict)
            for u,p in S:
                for v,c,y,L in adj[u]:
                    if t+c+b[v]>103:continue
                    if 2<=n<=4:
                        assert L[0]!='”'
                    # One price per possible residual and assignment label.
                    prices=follow[L,c]
                    prices[v]=min(prices.get(v,10**6),p+y)
            for (L,c),P in follow.items():
                if end in P:
                    # A completed shift cannot also continue on the same input.
                    assert len(P)==1
                    result[t+c,n,P[end]]+=count
                else:
                    nxt[t+c,tuple(sorted(P.items()))]+=count
        layer=nxt
        seen+=len(nxt)

    assert seen==368244 and len(result)==7471
    print('visited',seen,'prices',len(result),'total shifts',sum(result.values()))
    return result


def count(rows,hist):
    pool={(c,m,w) for p,a,r,x,y,(c,e,m,w) in rows if p==r==y==0 and x==a==ord(c)}
    base=Counter(m for c,m,w in pool)
    assert base=={13:7104,8:6872}
    result=Counter()
    for (t,n,m),count in hist.items():
        for z in range(105-t):
            for extra in product((8,13),repeat=z):
                ways=prod(base[h] for h in extra)
                for i in range(z+1):
                    l,r=extra[:i],extra[i:]
                    contact=(l[-1:]==(13,))+(r[:1]==(13,))
                    runs=[k for side in (l,r) for k,_ in groupby(side)]
                    bill=t+2*z-len(runs)+contact
                    if bill>104:continue
                    d=bill-n-z
                    delta=1-(extra[:1]==(8,) and i>0)-(extra[-1:]==(8,) and i<z)
                    x=aligned(n+z,d,delta,10)
                    y=m+13*z+sum(26+4*(a==13) for a in runs)
                    assert x<=capacity(26,'H') and y-3*(n+z)>capacity(9,'L')
                    for e in 'LMQH':
                        for v in range(10,26):
                            if y<=capacity(v,e)<x:
                                assert capacity(v-1,e)<y and x<=capacity(v+1,e)
                                result[e,bill,n+z,d,delta,v+1,x,y]+=ways*count
    assert len(result)==26 and sum(result.values())==1801702146
    return result


def replay(replay=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows=list(strict())
    OUT.mkdir(exist_ok=True)
    states=recover(rows,replay)
    shifts=list(isolated(rows,states))
    hist=histogram(rows,states)
    assert len(shifts)==54
    for t,n,m,path in shifts:
        assert m==min(p for j,k,p in hist if (j,k)==(t,n))
    for t,expected in [(101,447676416),(103,72356069376)]:
        total=sum(val for (i,n,m),val in hist.items() if i==t)
        assert total==expected
        print('Isolated charge',t,'distinct inputs',total)
    items=plans(shifts)
    assert len(items)==134
    groups=candidates(items)
    results=count(rows,hist)
    print('Winning pairs by input and correction level',sum(results.values()))
    with TABLE.open('w',encoding='ascii',newline='') as f:
        out=writer(f,lineterminator='\n')
        out.writerow(('level','cells_plus_repeats','cells','repeats','hanzi_minus_kanji_runs',
                      'aligned_version','aligned_bits','minimum_shift_bits','inputs'))
        for key,v in sorted(results.items()):
            out.writerow((*key,v))
    assert {key[:-1] for key in results}=={
        (e,s,n,d,t,v,x) for e in groups for s,n,d,t,x,y,v,path in groups[e]}
    counts={'L':(104,5731248),'M':(103,1794527160),'Q':(101,29),'H':(103,455)}
    with ZipFile(ARCHIVE,'w') as archive:
        for e in 'LMQH':
            first=min(groups[e])[0]
            hits=sum(val for key,val in results.items() if key[:2]==(e,first))
            assert (first,hits)==counts[e]
            print(e,'first charge',first,'winning inputs',hits)
            for s,n,d,t,x,y,v,path in sorted(groups[e]):
                assert y==min(k[-1] for k in results if k[:-1]==(e,s,n,d,t,v,x))
                print(e,'charge',s,'cells',n,'repeats',d,'version',v,'to',v-1,'bits',x,y)
                assert verify_input(e,v,v-1,path,x,y,archive,key=f'{e}-{v}-{x}')==x
    assert len(archive.namelist())==50


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--replay',action='store_true',help='Reuse the checked residual table')
    replay(**vars(parser.parse_args()))
