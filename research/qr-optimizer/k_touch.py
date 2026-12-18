"""Sharp local C-tail prices when the final Kanji consumes A4. See K_TOUCH.md."""
from collections import Counter
from math import inf
from subprocess import run, check_output

from larger import TMP
from mappings import CODECS, alphabet, units
from nojoin38 import word, Word
from pair_l import checked_distances
from reverse_shrink import catalogue
from round_price import passes

MINIMUM=(41,31,28,24,23)
PROBE=r"""
#define main k_touch_control
#include "narrow_l.cpp"
#undef main
int main(){
    Tight task(true);
    int n,d;
    Mask mask;
    string x,y,q;
    if(!(cin>>n)) return 2;
    for(int i=0;i<n;i++){
        if(!(cin>>x>>y>>mask>>d)) return 3;
        task.add({unhex(x),unhex(y),mask,20,false,false},8);
        if(task.fixed[20].at(unhex(x)).back().e.d!=d) return 4;
    }
    Tight::State s{};
    s.page=20;
    s.mode=8;
    s.marked=true;
    task.lim.headers=100;
    s.headers=76;
    while(cin>>task.lim.cells>>task.lim.d>>task.lim.words>>task.lim.u
             >>task.lim.ascii>>q)
        cout<<task.lateArrival(unhex(q),s)<<'\n';
    return cin.eof() ? 0:5;
}
"""


def kanji():
    # A4 at the front of the intact pair may occur anywhere in x.
    inventory=set()
    touch=set()
    for c,words in alphabet():
        y=units(c).get(20)
        if not y or len(y)!=2:
            continue
        for x in words:
            r=word(c,x,y)
            t=Word(x[::-1],y[::-1],r.v,r.d)
            inventory.add(t)
            for i in range(len(t.x)):
                if t.x[i:i+2] in (b'\xa4',b'\xa4\xa1'):
                    assert i==1 and len(t.x)==2
                    touch.add(t)
    assert len(inventory)==23282 and Counter(r.d for r in touch)=={0:83,1:148}
    print('Kanji rules',len(inventory),'touching A4 A1',len(touch))
    return inventory,touch


def candidates(pages,touch):
    keep={}
    for p,rules in sorted(pages.items()):
        rows={(x[::-1],a,d) for a,rs in rules.items() for x,v,d in rs}
        cross={(x[:2],a,d) for x,a,d in rows if len(x)==3 and x[1]==a}
        _,two=checked_distances(rows|cross)
        def price(r):
            a,b=r.y
            return r.d+max(two.get((a,b,False),inf),two.get((b,0xa1,True),inf))
        eligible={r:price(r) for r in touch if price(r)<=4}
        if eligible:
            assert not cross
            keep[p]=eligible
    assert {p:len(v) for p,v in keep.items()}=={7:8,21:4,22:2}
    assert {(p,r.x.hex()) for p,row in keep.items() for r,v in row.items() if v<=3}=={
        (7,'c9a4'),(7,'6fa4'),(7,'f8a4')}
    for p,row in keep.items():
        for r,d in sorted(row.items()):
            assert min(r.y)>=128 and r.v==1<<(29 if p==21 else 28)
            assert r.d==(0 if p==21 else 1)
            print('Candidate',p,r.x.hex(),r.y.hex(),'pair floor',d)
    return keep


def unrestricted(rules,y,d,limit):
    # Entry language A1 .* y in reverse scan order. No ASCII steps.
    def entry(c,wrap):
        if c==0xa1:
            yield 0,1
        yield 1,1
        if c==y[0]:
            yield 1,3
        if c==y[1]:
            yield 3,2
    moves=[(x[::-1],bytes([a]),cost) for a,rs in rules.items() for x,v,cost in rs]
    return passes(moves,False,limit,d,edges_for=entry,states=4,ascii_cost=limit+1)


def floors(pages,keep):
    for p,row in keep.items():
        for r,minimum in sorted(row.items()):
            assert unrestricted(pages[p],r.y,4-r.d,22)==inf
            if minimum<=3:
                m=unrestricted(pages[p],r.y,3-r.d,37)
                assert m==(23 if r.x==b'\xc9\xa4' else inf)
            if minimum<=2:
                assert unrestricted(pages[p],r.y,2-r.d,37)==inf
    print('All joins at d <= 4 require at least 23 C words')
    print('Through 37 C words need d >= 3, at equality only C9 A4 on page 7')


def inverse(p,rules,row,strict=False):
    # Undo C until queue q, stored in physical order, can admit K.
    # A hit includes the change in joins from adding K to C.
    root={r.y[::-1]:r for r,d in row.items() if d<=(3 if strict else 4)}
    assert len(root)==sum(d<=(3 if strict else 4) for d in row.values())
    budget=(3 if strict else 4)-min(r.d for r in root.values())
    front={(x[1:],v,d,0) for a,rs in rules.items() for x,v,d in rs
           if len(x)>1 and x[0]==a and d<=budget}
    seen=set()
    n=0
    while front:
        n+=1
        cap=0 if strict else max((j for j in range(4) if MINIMUM[j]>n),default=-1)
        fresh=set()
        for q,mask,d,j in front:
            if len(q)>=3 and q[-1]==0xa1 and q[:2] in root:
                k=root[q[:2]]
                total=j+bool(mask & k.v)
                if strict:
                    assert total>0
                else:
                    assert n>=MINIMUM[total]
            if j>cap:
                continue
            for x,v,c in rules.get(q[0],()):
                common=mask&v
                u=j+bool(common)
                if u<=cap and d+c<=budget:
                    fresh.add((q[1:]+x,common or v,d+c,u))
        seen.update(front)
        front=fresh-seen
    print('Page',p,'C budget',budget,'zero joins' if strict else 'bounded joins',
          'depth',n,'states',len(seen))
    return n,len(seen)


# For each join cap, give the queue after K and the reversed C base
# words in scan order. The emitted C bytes are determined by the queue.
WITNESSES=(
    ('a1c9eda18f',
     'a1 c9 eda1 8f a1 b9 f0 af a1 f0 f0 a7 a1 e0 f0 fd a1 d0 f0 eda1 c0 f0 f0 '
     'c0 e0 f0 b0 e0 e0 b0d0 e0 d0 d0 d0 c0 d0 b0d0 d0 c0 c0 b0d0'),
    ('a19881a18f',
     'a1 9881 a1 8f a1 fd a1 af a1 eda1 a7 a1 f0 fd a1 e0 eda1 d0 f0 d0 e0 d0 d0 '
     'd0 c0 d0 b0d0 d0 c0 c0 b0d0'),
    ('a1a7a18f',
     'a1 a7 a1 8f a1 fd a1 af a1 eda1 a7 a1 f0 fd a1 e0 eda1 d0 f0 c0 f0 b0 e0 '
     'b0d0 d0 c0 c0 b0d0'),
    ('a1eda18f',
     'a1 eda1 8f a1 f0 af a1 e0 a7 a1 d0 fd a1 c0 eda1 b0 f0 b0 e0 b0d0 d0 c0 c0 '
     'b0d0'),
    ('a1eda18f',
     'a1 eda1 8f a1 f0 af a1 e0 a7 a1 d0 fd a1 c0 eda1 b0 f0 b0 e0 b0d0 d0 c0 '
     'b0d0'),
)


def controls(inventory):
    k=Word(b'\xc9\xa4',b'\xa1\x8f',1<<28,1)
    assert k in inventory
    tests=[]
    for j,(raw,items) in enumerate(WITNESSES):
        q=bytes.fromhex(raw)
        assert q.startswith(b'\xa1') and q.endswith(k.y) and len(q)>=3
        incoming=k.x+q[:-2]
        assert incoming+k.y==k.x+q and incoming[1:3]==b'\xa4\xa1'
        xs=list(map(bytes.fromhex,items.split()))
        merged=b''.join(xs)
        assert merged.startswith(q)
        emitted=merged[len(q):]
        assert len(emitted)==len(xs)==MINIMUM[j]
        d,mask,joins=k.d,k.v,0
        for a,x in zip(emitted,xs):
            y=bytes([a])
            c=y.decode(CODECS[7])
            assert not c.isascii() and units(c)[7]==y
            r=word(c,x[::-1],y)
            assert q and (q+y).startswith(x)
            q=(q+y)[len(x):]
            d+=r.d
            common=mask&r.v
            joins+=bool(common)
            mask=common or r.v
        assert not q and joins==j and d==(3 if j else 4)
        m=len(xs)
        print('Join cap',j,'C words',m,'K+C data bits',13+8*m,'d',d,
              'input',incoming.hex(),'C physical bytes',emitted[::-1].hex())
        tests.extend([((1,d,m,j,0,incoming),True),
                      ((1,d,m-1,j,0,incoming),False),
                      ((1,d-1,m,j,0,incoming),False),
                      ((1,d,m,j,0,incoming[1:]),False),
                      ((0,d,m,j,0,incoming),False)])
        if j:
            tests.append(((1,d,m,j-1,0,incoming),False))

    # Prefix lookahead tests. The first two are local parsing controls,
    # with no claim that the arbitrary queue closes in its entirety.
    tests.extend([((2,4,23,4,0,b'\xc9\xa4'+incoming),True),
                  ((1,4,23,4,0,b'\xc9\xa4'+incoming),False),
                  ((1,3,100,0,0,incoming),False),
                  ((1,4,22,4,1,incoming),True),
                  ((1,5,22,4,0,incoming),True)])
    TMP.mkdir(exist_ok=True)
    exe=TMP/'k-touch-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH',
         '-DQR_ROUND','-DQR_LATE4','-DQR_K_TOUCH','-I.','-x','c++','-','-o',exe],
        input=PROBE.encode(),check=True)
    buf=str(len(inventory))+'\n'
    buf+=''.join(f'{x.hex()} {y.hex()} {v} {d}\n' for x,y,v,d in sorted(inventory))
    buf+=''.join(' '.join(map(str,t[:-1]))+' '+t[-1].hex()+'\n' for t,_ in tests)
    answer=check_output([exe],input=buf.encode()).splitlines()
    assert answer==[b'1' if ok else b'0' for _,ok in tests]
    print('Checked',len(inventory),'C++ charges and',len(answer),'C++ controls')


def verify():
    inventory,touch=kanji()
    controls(inventory)
    _,pages=catalogue()
    keep=candidates(pages,touch)
    floors(pages,keep)
    for p,row in keep.items():
        assert inverse(p,pages[p],row)=={7:(41,623607),21:(13,177),22:(19,1225)}[p]
    assert inverse(7,pages[7],keep[7],strict=True)==(44,3917)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
