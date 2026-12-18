"""Forward prefix budget for M550 row 12. See QUEUE128.md."""
from pathlib import Path
import sys


def bound(n,m,d,k,L):
    return 4*(k+min(13-n+L,43-n-m))>=15+5*d


def check(path):
    starts=set()
    ends=set()
    rules={}
    for row in path.read_text().splitlines():
        a,b,p,mode,mask,_=row.split()
        p,mode,mask=map(int,(p,mode,mask))
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        if not p or (mode==4 and len(y)!=1):continue
        assert len(y)==1+(mode!=4)
        k=int(len(x)==2 and bool(mask&(1<<20)))
        h=int(len(x)==2 and bool(mask&(1<<29)) and
              (161<=x[0]<=164 or 176<=x[0]<=250))
        d=len(x)-1-k-h
        assert d>=0
        if len(y)>len(x) and y.startswith(x):
            starts.add((p,mode,a,b))
            assert not mask&(1<<3)
        if y in x[1:]:
            ends.add((p,mode,a,b))
            assert d>=1 and not k
        rules[p,mode,a,b]=d,k,h
    assert len(starts)==5 and all(m==13 for p,m,a,b in starts)
    assert ends
    print(len(starts),'initial and',len(ends),'terminal spelling pairs')
    queue=b''
    n=m=d=k=eligible=0
    strict='a1 b1b1 b1 a1c0 a1 c0a1 b1 c0a1 a1 c0c0 a1 a1a6 c0 c0 a1b1 a1a6 c0 a1a7'
    expanded='a1b1 b1b1 a1c0 a1c0 a1b1 c0a1 a1c0 c0a1 a1a6 c0c0 a1b1 a1a6 c0 a1 a7 b7 c0 a8'
    for i,(a,b) in enumerate(zip(strict.split(),expanded.split(),strict=True)):
        p,mode=(29,13) if i<12 else (6,4)
        D,K,H=rules[p,mode,a,b]
        x,y=bytes.fromhex(a),bytes.fromhex(b)
        queue+=y
        assert queue.startswith(x)
        queue=queue[len(x):]
        n+=mode!=4
        m+=mode==4
        d+=D
        k+=K
        eligible+=K+H
        assert eligible==n-d-len(queue)
        assert bound(n,m,d,k,len(queue))==(i<17)
    assert (n,m,d,k,queue.hex())==(12,6,1,0,'b7c0a8')
    print('First rejected after 18 words, need five Kanji but at most four available')


def budgets():
    tests=0
    # Relax the continuation to arbitrary eligibility markings and charge
    # one terminal word with at least one d.
    for n in range(15):
        for m in range(31):
            for d in range(2):
                for L in range(1,n-d+1):
                    past=n-d-L
                    for k in range(min(7,past)+1):
                        for D in range(d+1,3):
                            future=14-D-past
                            if not 0<=future<=43-n-m:continue
                            for K in range(k,min(7,k+future)+1):
                                price=8*58+32*42-5*(14-D)-4*K
                                if price<=1728:
                                    assert bound(n,m,d,k,L)
                                    if d:assert bound(n,m,0,k,L)
                                tests+=1
    print(tests,'budgets checked')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    check(Path(sys.argv[1]))
    budgets()
