"""Check GBStart lookahead, dot sources and actual accepted controls. See GB_MARK.md."""
from collections import Counter
from subprocess import run, check_output

from cuts import factors
from gsc_price import G, C
from larger import TMP
from mappings import HANZI, SHARED, CODECS, alphabet, units
from nojoin38 import word

PROBE=r"""
#include <memory>
#define main gbmark_control
#include "narrow_l.cpp"
#undef main
int main(){
    int n;
    if (!(cin>>n)) return 2;
    string x,y;
    {
        auto gb=make_unique<GBStart>();
        for(int i=0;i<n;i++) {
            if(!(cin>>x>>y)) return 3;
            gb->offer({unhex(x),unhex(y),0,29,false,false});
        }
        for(int i=0;i<65536;i++) {
            int price;
            if(!(cin>>price) || gb->b7[i]!=price) return 4;
        }
        int cases;
        if(!(cin>>cases)) return 5;
        for(int i=0;i<cases;i++) {
            int left,spare,expected;
            if(!(cin>>x>>left>>spare>>expected)) return 6;
            if(gb->needsDot(unhex(x),left,spare)!=expected) return 7;
        }
    }
    Limits v;
    while(cin>>v.cells>>v.t>>v.u>>v.d>>v.k>>v.omitted>>v.tail>>n) {
        auto gb=make_unique<GBStart>();
        for(int i=0;i<n;i++){
            Mask mask;
            int page,byte,dot;
            if(!(cin>>x>>y>>mask>>page>>byte>>dot)) return 8;
            gb->add({unhex(x),unhex(y),mask,page,bool(byte),bool(dot)});
        }
        for(int p=3;p<=24;p++) {
            gb->rings[p].build(gb->last[p]);
            gb->bounds[p][0].build(gb->last[p],128,0);
            gb->bounds[p][1].build(gb->last[p],0,128);
            gb->bounds[p][2].build(gb->last[p],128,128);
        }
        try {
            gb->run(v);
            return 9;
        } catch (const runtime_error& e) {
            if(string(e.what())!="Possible GB2312 case") return 10;
            cout<<"Accepted "<<v.cells<<" pairs, "<<v.t<<" in Byte, "
                <<v.tail<<" singletons, "<<v.d<<" d, "<<v.u<<" joins"<<endl;
        }
    }
    return cin.eof() ? 0:11;
}
"""


def inventory():
    moves=set()
    marks=set()
    for c,words in alphabet():
        if c.isascii():
            continue
        for y in {units(c).get(29),SHARED.get(c)}-{None}:
            assert len(y)==2 and min(y)>=128
            for x in words:
                if min(x)<128:
                    continue
                r=word(c,x,y)
                assert 0<=r.d and (len(x)<3 or r.d==2)
                if c=='·':
                    marks.add((x,r.d))
                moves.add((x,y))
    assert marks=={(b'\xb7',0),(b'\xc2\xb7',1)}
    return sorted(moves)


def sources(moves):
    # A table entry records one plus the earliest B7 offset among
    # matching words. A zero second key byte means only one remains.
    positions=[0]*65536
    for x,y in moves:
        if 0xb7 not in y:
            continue
        fee=y.index(0xb7)+1
        second=range(128,256) if len(x)==1 else [x[1]]
        for b in [0,*second]:
            i=x[0]*256+b
            if not positions[i] or fee<positions[i]:
                positions[i]=fee
    print('GB and shared high rules',len(moves),'B7 positions',sorted(Counter(positions).items()))
    return positions


def arithmetic():
    # Compare against all counts of previous three-byte words and
    # both lengths of the dot. Test rejection just past the boundary.
    tests=[]
    for n in range(1,35):
        for d in range(19):
            last=max(2*(n-1)+i+j for i in range(n) for j in (0,1) if 2*i+j<=d)
            assert last==2*(n-1)+min(n,(d+1)//2)
            for excess in (0,1):
                tests.append(((b'\x80'*(last+excess)+b'\xb7').hex(),n,d,1-excess))
    return tests


def plans():
    yield G,bytes.fromhex('a1a4'),C,0
    a=bytes.fromhex('A1B1 A7A2 BFB2 D5E9 A7B7 A8A6 A7B7 A1A7 A6A7')
    for y in ('88','a4'):
        yield a,bytes.fromhex('A1A4 A1A7'),bytes.fromhex('b2c0'+y+'a1d0d088a1d0a3a1d3b1c1d19f'),8


def control(a,s,b,t):
    # Reconstruct the strict spelling and every intermediate lead.
    raw=a+s+b
    text=a.decode(CODECS[29])+s.decode('euc_kr')+b.decode(CODECS[22])
    cells=(len(a)+len(s))//2
    [(guess,old)]=factors(text,raw,False)
    assert not guess
    mask=d=u=k=0
    q=b''
    rules=[]
    for i,(c,(x,_)) in enumerate(zip(text,old,strict=True)):
        page=29 if i<len(a)//2 else 30 if i<cells else 22
        byte=page==22 or (page==29 and i>=len(a)//2-t)
        y=SHARED[c] if page==30 else units(c)[page]
        v=word(c,x,y)
        common=mask&v.v
        mask=common or v.v
        u+=bool(common)
        d+=v.d
        k+=len(x)==2 and units(c).get(20)==x
        assert (q+y).startswith(x)
        q=(q+y)[len(x):]
        assert bool(q)==(i+1<len(text))
        rules.append((x.hex(),y.hex(),v.v,page,int(byte),int(c=='·')))
        # GBStart keeps only the native twin of strict Byte pairs.
        if byte and page==29 and HANZI.get(c)==y:
            rules.append((x.hex(),y.hex(),v.v,page,0,0))
    assert (cells,t,u,d,k,len(b))==((11,8,4,10,0,16) if t else (21,0,17,15,0,37))
    return [(cells,t,u,d,k,0,len(b),len(rules)),*rules]


def verify():
    moves=inventory()
    tests=arithmetic()
    rows=[(len(moves),),*((x.hex(),y.hex()) for x,y in moves),
          sources(moves),(len(tests),),*tests]
    for p in plans():
        rows.extend(control(*p))
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    TMP.mkdir(exist_ok=True)
    exe=TMP/'gb-mark-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
         '-DQR_GSC','-DQR_GBMARK','-DQR_ORDER','-I.','-x','c++',
         '-','-o',exe],input=PROBE.encode(),check=True)
    log=check_output([exe],input=data.encode()).decode()
    assert log.count('Accepted ')==3
    print('Checked 65536 C++ slots and',len(tests),'boundaries')
    print(log,end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
