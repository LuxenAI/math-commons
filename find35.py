"""Check low-byte dot sources in FIND35.md."""
from larger import TMP,tables
from subprocess import run,check_output
from mappings import alphabet,units,SHARED
from nojoin38 import word
PROBE=r"""
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main
int main() {
    Tight ft(false);
    string x,y;
    int p,m,dot;
    Mask v;
    while(cin>>x>>y>>p>>m>>v>>dot) if(p==20 || p==28) {
        Edge e{unhex(x),unhex(y),v,p,m==4,bool(dot)};
        ft.add(e,m);
    }
    if(!cin.eof()) return 2;
    for(int p:{20,28}) for(int i=0;i<65536;i++)
        if(ft.dotSources[p==28][i]) cout<<p<<" "<<i<<"\n";
    return cout?0:3;
}
"""

def verify():
    keys=(bytes.fromhex('b7'),bytes.fromhex('8174'),bytes.fromhex('8256'))
    dots={(x.hex(),word('·',x,SHARED['·']).d) for x in set(units('·').values())}
    assert dots=={('b7',0),('a150',1),('c2b7',1)}
    sources={20:set(),28:set()}
    shared=set()
    for c,words in alphabet():
        if c.isascii():
            continue
        for x in words:
            if c in SHARED and word(c,x,SHARED[c]).d==0:
                y=SHARED[c]
                assert len(y)==2 and min(y)>=128
                if 183 in y:
                    shared.add((x.hex(),y.hex()))
            for p in sources:
                y=units(c).get(p)
                if y is None or word(c,x,y).d:
                    continue
                assert y[0]>=128
                if len(y)==1:
                    assert p==20 and x==y and word(c,x,y).v&(1<<20)
                else:
                    assert len(y)==2
                    if any(t in y for t in keys):
                        assert len(x)==2
                        sources[p].add(int.from_bytes(x,'big'))
    assert shared=={('8174','a1b7'),('8256','a3b7'),('a1b7','a1b7'),('a3b7','a3b7')}
    print('B7 in zero-d S',sorted(shared))
    TMP.mkdir(exist_ok=True)
    path=TMP/'find35-words.txt'
    tables(path)
    exe=TMP/'find35-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
         '-DQR_FIND35','-I.','-x','c++','-','-o',exe],input=PROBE.encode(),check=True)
    with path.open('rb') as f:
        rows=check_output([exe],stdin=f).splitlines()
    for p,n in [(20,60),(28,285)]:
        actual={int(x) for r in rows for o,x in [r.split()] if int(o)==p}
        assert actual==sources[p] and len(actual)==n
        print('Verified',p,n,'two-byte sources')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
