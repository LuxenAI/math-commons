"""Small reverse leads and preservation of an A4 A1 pair. See LATE4.md."""
from collections import defaultdict
from math import inf
from subprocess import run,check_output
from larger import TMP
from mappings import alphabet,units,HANZI
from nojoin38 import word
from pair_l import PAGES,checked_distances

PAIR=bytes.fromhex('a4a1')
P=(0,20,26,28,29)
PROBE=r"""
#define main late4_control
#include "narrow_l.cpp"
#undef main
int main() {
    Tight task(true);
    task.lim.headers=100;
    Tight::State s{};
    s.marked=true;
    s.mode=4;
    int rem;
    string hex;
    while(cin>>s.page>>s.mode>>rem>>task.lim.d>>task.lim.t>>task.lim.cells
             >>task.lim.u>>task.lim.ascii>>hex) {
        s.headers=100-rem;
        cout<<task.lateArrival(unhex(hex),s)<<'\n';
    }
    return cin.eof() ? 0:2;
}
"""


def inventory():
    moves=defaultdict(set)
    single=defaultdict(set)
    for c,words in alphabet():
        if c.isascii():
            continue
        data=units(c)
        assert c not in HANZI or data[29]==HANZI[c]
        for x in words:
            for p,y in data.items():
                r=word(c,x,y)
                a,b=x[::-1],y[::-1]
                if p in PAGES:
                    assert len(b)==1 and b[0]>=128
                    single[p].add((a,b[0],r.d))
                    if len(a)==3 and a[1]==b[0]:
                        single[p].add((a[:2],b[0],r.d))
                    if p==3:
                        moves[0].add((a,b,r.d))
                else:
                    assert p in P and len(a)<=2+r.d
                    moves[p].add((a,b,r.d))
                    if len(b)==1:
                        assert p==20
                        if a==b:
                            assert r.v & (1<<20)
                        else:
                            assert r.d==2 and len(a)==3
    costs={}
    for p in PAGES:
        _,two=checked_distances(single[p])
        costs[p]=two.get((PAIR[0],PAIR[1],False),inf)
    assert min(costs.values())==5
    print('A4 A1 lower d by finite singleton page',[(p,c) for p,c in costs.items() if c<inf])
    return moves


def replay(q,steps,cost):
    assert steps and sum(d for x,y,d in steps)==cost
    for x,y,d in steps[:-1]:
        z=q+y
        assert z.startswith(x) and len(z)>len(x)
        q=z[len(x):]
    x,y,d=steps[-1]
    assert x.startswith(q+y)


def close(rules,start):
    # A terminal has q+y equal to a prefix of x, including crossings.
    todo=list(start)
    for x,y,d in sorted(rules):
        for i in range(1,len(x)-len(y)+1):
            if x[i:i+len(y)]==y:
                todo.append((x[:i],d,((x,y,d),)))
    best={}
    ordered=sorted(rules)
    while todo:
        q,d,path=todo.pop()
        if d>4 or q in best and best[q][0]<=d:
            continue
        assert PAIR not in q
        replay(q,path,d)
        best[q]=(d,path)
        if q[-1]<128:
            a=q[-1:]
            todo.append((a+q[:-1],d,((a,a,0),)+path))
        for x,y,k in ordered:
            z=x+q
            if d+k<=4 and len(z)>len(y) and z.endswith(y):
                todo.append((z[:-len(y)],d+k,((x,y,k),)+path))
    return best


def verify():
    moves=inventory()
    unmarked=close(moves[0],[])
    assert set(unmarked)=={b'\x83'} and unmarked[b'\x83'][0]==1
    prices={}
    allq={PAIR,b'\xff'}
    witnesses=0
    for p in P:
        for left in (0,12):
            initial=[(q,d,path) for q,(d,path) in unmarked.items()] if left else []
            rows=close(moves[p],initial)
            prices[p,left]={q:d for q,(d,path) in rows.items()}
            for q,(d,path) in sorted(rows.items()):
                assert len(q)<=3 and (d==4 or len(q)==1)
                print('Page',p,'room',left,'q',q.hex(),'d',d,
                      ' '.join(f'{x.hex()}/{y.hex()}' for x,y,k in path))
                witnesses+=1
                allq.add(q)

    # Test every computed witness, all smaller d, and page mismatches.
    expected=[]
    for p in P:
        for left in (0,12):
            for q in sorted(allq):
                for d in range(5):
                    expected.append(((p,4,left,d,0,0,0,0,q),prices[p,left].get(q,inf)<=d))
    # Check the boundary for a still-pending A4 A1 pair. At five d a
    # singleton tail can already close such a pair, so leave it alone.
    for p,mode in [(26,4),(28,4),(29,4),(20,4),(20,8)]:
        for d in range(6):
            for t,h,u,a in [(0,0,0,0),(2,3,1,1),(3,2,0,2)]:
                m=t if mode==4 else h
                n=(3*m+2*d+u+1 if (p,mode)==(20,4) else 2*m+d)+a
                for index in (max(0,n-1),n,n+1):
                    q=b'\x88'*index+PAIR
                    expected.append(((p,mode,24,d,t,h,u,a,q),d>=5 or index<n))
    TMP.mkdir(exist_ok=True)
    exe=TMP/'late4-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH',
         '-DQR_ROUND','-DQR_LATE4','-I.','-x','c++','-','-o',exe],input=PROBE.encode(),check=True)
    stream=''.join(' '.join(map(str,values[:-1]))+' '+values[-1].hex()+'\n'
                   for values,_ in expected)
    result=check_output([exe],input=stream.encode()).splitlines()
    assert result==[b'1' if good else b'0' for _,good in expected]
    print('Checked',witnesses,'local terminal paths and',len(result),'C++ controls')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
