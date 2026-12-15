"""Verify every positional one- and two-mark inequality on 22. See POSITION.md."""
from subprocess import check_output, run
from larger import TMP
from mappings import CODECS, alphabet, units
from nojoin38 import word
from pair_l import checked_distances
from queue_prices import best_suffix, bound, tails

PROBE=r"""
#define main interval_control
#include "narrow_l.cpp"
#undef main
int main() {
    Tight task(false);
    int count,d;
    Mask mask;
    string x,y;
    if (!(cin>>count)) return 2;
    vector<Edge> rules;
    int least[4]={0,100,100,100};
    while (count--) {
        if (!(cin>>x>>y>>mask>>d)) return 3;
        task.add({unhex(x),unhex(y),mask,22,true,false},4);
        auto e=task.fixed[22].at(unhex(x)).back().e;
        if (d!=e.d) return 4;
        least[e.x.size()]=min(least[e.x.size()],1+d);
        rules.push_back(e);
    }
    task.fitsPosition("x",100);
    auto& tab=task.position;
    // Check every forward projection independently of the reverse
    // shortest-path calculation. Each possible output costs 1+d.
    int64_t tested=0;
    auto check=[&](int lhs,int rhs) {
        if (lhs<0 || lhs>rhs) throw runtime_error("Failed price inequality");
        tested++;
    };
    for(int n=1;n<=PositionBound::N;n++) {
        for(int i=0;i<n;i++) {
            // Both marks untouched. It suffices to check the cheapest
            // rule of each length for all choices of their bytes.
            for(int h=1;h<=min(3,i);h++) {
                for(int a=0;a<256;a++) {
                    check(tab.one(n,i,a),least[h]+tab.one(n-h+1,i-h,a));
                    if(i+1<n) for(int b=0;b<256;b++)
                        check(tab.val(n,i,a,b),least[h]+tab.val(n-h+1,i-h,a,b));
                }
            }
            for(auto& e:rules) {
                int h=e.x.size(),fee=1+e.d,l=n-h+1;
                if(l<=0) {
                    if(e.x[n]!=e.y[0]) continue;
                    if(l<0) return 5;
                }
                auto byte=[&](int j){return (unsigned char)e.x[j];};
                int y=(unsigned char)e.y[0];
                int merged=fee+(l==0 ? 0 : tab.one(l,l-1,y));
                if(i<h) check(tab.one(n,i,byte(i)),merged);
                if(n==1) continue;
                int j=(i+1)%n;
                if(i<h && j<h) {
                    check(tab.val(n,i,byte(i),byte(j)),merged);
                } else if(i<h || j<h) {
                    // Project both positions. A consumed mark lands on
                    // the appended output. The other shifts left by h.
                    int u=i<h ? l-1 : i-h;
                    int v=j<h ? l-1 : j-h;
                    if(l<2 || (u+1)%l!=v) return 6;
                    for(int c=0;c<256;c++) {
                        int a=i<h ? byte(i):c,b=j<h ? byte(j):c;
                        check(tab.val(n,i,a,b),fee+tab.val(l,u,i<h ? y:c,j<h ? y:c));
                    }
                }
            }
        }
    }
    cout<<tested<<'\n';
    int budget;
    while(cin>>x>>budget) {
        auto r=unhex(x);
        int value=tab.bound(r);
        if(!task.fitsPosition(r,budget) || !task.fitsPosition(r,value) ||
           task.fitsPosition(r,value-1)) return 7;
        cout<<value<<'\n';
    }
    return cin.eof() ? 0:8;
}
"""


def inventory():
    rules={}
    moves=[]
    for c,words in alphabet():
        if c.isascii() or 22 not in units(c):
            continue
        y=units(c)[22]
        assert len(y)==1 and y[0]>=128 and y.decode(CODECS[22])==c
        for x in sorted(words):
            r=word(c,x,y)
            assert r.d>=0 and not (len(x)==3 and x[1]==y[0])
            rules[x,y[0]]=r.d,int(len(x)==2 and x==units(c).get(20))
            moves.append(f'{x.hex()} {y.hex()} {r.v} {r.d}')
    assert len(rules)==len(moves)==523
    return rules,moves


CASES=[
    ('eca1ece8a1',9,3,9,'eca7e8a7f6a7b3d19f'),
    ('ece8a1eca1',9,3,11,'ece8a7a7e8a7f6a7b3d19f'),
    ('a7b3a7a3',5,4,9,'a7b3c2a7b3a7b3d19f'),
]


def sharp(rules,old,values):
    # The two rotations agree on every mark used in the older test.
    a,b=(bytes.fromhex(t[0]) for t in CASES[:2])
    assert a[2:]+a[:2]==b and (a[-1],a[0])==(b[-1],b[0])
    assert sorted(zip(a,a[1:]))==sorted(zip(b,b[1:]))
    for (raw,earlier,d,m,y),value in zip(CASES,values,strict=True):
        q=bytes.fromhex(raw)
        assert bound(q,old)==earlier and value==d+m
        # Independent full-queue paths in both lexicographic orders.
        for d_first in (True,False):
            score,payload=best_suffix(rules,q,d_first)
            assert score==(d,m) and payload==y
        print(raw,'prior',earlier,'positional',value,'minimum d',d,
              'minimum C words',m,'data bits',8*m,'emitted',y)


def verify():
    rules,moves=inventory()
    samples=list(tails(rules))
    assert len(samples)==77
    old=checked_distances([(x,y,d+1) for (x,y),(d,_) in rules.items()])
    TMP.mkdir(exist_ok=True)
    exe=TMP/'position-probe'
    run(['g++','-std=c++20','-O2','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH',
         '-DQR_ROUND','-DQR_POSITION','-D_GLIBCXX_ASSERTIONS','-I.','-x','c++',
         '-','-o',exe],input=PROBE.encode(),check=True)
    data=[str(len(moves)),*moves,*(f'{q.hex()} {d+m}' for _,q,d,_,m in samples)]
    data.extend(f'{q} {d+m}' for q,_,d,m,_ in CASES)
    checks,*results=map(int,check_output([exe],input=('\n'.join(data)+'\n').encode()).split())
    assert checks==19077216
    print('Page 22 rules',len(moves),'local inequalities',checks)
    sharp(rules,old,results[len(samples):])
    results=results[:len(samples)]
    stronger=tight=0
    choices=[]
    for (level,q,d,k,m),v in zip(samples,results,strict=True):
        earlier=bound(q,old)
        assert earlier<=v<=d+m
        stronger+=earlier<v
        tight+=v==d+m
        choices.append((v-earlier,level,q.hex(),earlier,v,m+d))
    print('Actual suffixes',len(samples),'strict improvements',stronger,'tight scores',tight)
    assert (stronger,tight)==(43,5)
    for _,level,q,prior,v,actual in sorted(choices,reverse=True)[:5]:
        print(level,q,'unpositioned',prior,'positional',v,'actual',actual)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
