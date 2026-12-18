"""Zero excess through the shared dot. See ZERO35.md."""
from collections import defaultdict
from pathlib import Path
from subprocess import check_output,run
from larger import TMP,tables
from mappings import alphabet,units,SHARED
from nojoin38 import word
from pair_l import PAGES
EXPECTED={22:164367,26:26838,29:55125}

PROBE=r"""
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main
int main() {
    Tight ft(false);
    string x,y;
    int p,m,dot;
    Mask v;
    while(cin>>x>>y>>p>>m>>v>>dot) if (p==22 || p==26 || p==29) {
        Edge e{unhex(x),unhex(y),v,p,m==4,bool(dot)};
        ft.add(e,m);
    }
    if (!cin.eof()) return 2;
    string hex="0123456789abcdef";
    for(int p:{22,26,29}) {
        ft.buildZero(p);
        for(auto& [q,m]:ft.zero35[p]) {
            cout<<p<<' ';
            for(unsigned char b:q) cout<<hex[b/16]<<hex[b%16];
            cout<<' '<<m<<'\n';
        }
    }
    return cout ? 0:3;
}
"""

def roots():
    for line in Path(__file__).with_name('span35.inc').read_text().splitlines():
        if line.startswith('4 0 '):
            _,_,q,m=line.split()
            yield bytes.fromhex(q),int(m)

def prices(page):
    # At d=0 a positive step can consume at most one byte of its own
    # output. Try both the complete y and the suffix after its first byte.

    rules=defaultdict(set)
    for c,words in alphabet():
        if c.isascii() or page not in units(c):
            continue
        y=units(c)[page]
        assert min(y)>=128
        for x in words:
            r=word(c,x,y)
            if r.d==0 and min(x)>=128:
                assert len(x)<=2
                rules[y].add(r)
                if len(y)>1:
                    rules[y[1:]].add(r)
    lengths=sorted(set(map(len,rules)))
    levels=[set() for _ in range(36)]
    for q,m in roots():
        levels[m].add((q,0))
    done=set()
    result={}
    for m,bucket in enumerate(levels):
        for q,v in bucket:
            result.setdefault(q,m)
            if m==35 or (q,v) in done:
                continue
            done.add((q,v))
            for k in lengths:
                if k>len(q):
                    break
                for r in rules.get(q[-k:],()):
                    if r.v&v:
                        continue
                    z=r.x+q
                    if len(z)>len(r.y) and z.endswith(r.y):
                        levels[m+1].add((z[:-len(r.y)],r.v))
        bucket.clear()
    return result

def check(path):
    exe=TMP/'zero35-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
         '-DQR_SPAN37','-DQR_SPAN35','-DQR_PRE30','-DQR_ZERO35','-I.','-x','c++','-','-o',exe],input=PROBE.encode(),check=True)
    with path.open('rb') as f:
        rows=check_output([exe],stdin=f)
    assert rows.count(b'\n')==sum(EXPECTED.values())
    for p,n in EXPECTED.items():
        cpp={bytes.fromhex(q.decode()):int(m) for row in rows.splitlines()
             for e,q,m in [row.split()] if int(e)==p}
        answer=prices(p)
        assert len(cpp)==n and cpp==answer
        print('Verified',p,len(answer),'queues',flush=True)


def verify():
    y=SHARED['·']
    assert y==bytes.fromhex('a1a4')
    dots={(x.hex(),word('·',x,y).d) for x in units('·').values() if min(x)>=128}
    assert dots=={('b7',0),('c2b7',1)}
    creators=set()
    for c,words in alphabet():
        if c.isascii():
            continue
        for x in words:
            if min(x)<128:
                continue
            if c in SHARED and not word(c,x,SHARED[c]).d:
                # The initial S output byte is never B7. An overlap
                # with this byte cannot provide B7 from the output.
                assert SHARED[c][0]!=183
                assert 183 not in SHARED[c] or 183 in x
            if 183 not in x:
                for p,y in units(c).items():
                    if p in PAGES and y==b'\xb7' and not word(c,x,y).d:
                        creators.add((p,x.hex()))
    assert creators=={(4,'a1'),(4,'a1a6'),(6,'a1'),(6,'a1a6'),(7,'c7')}
    print('Zero-d pages introducing B7',sorted(creators),flush=True)
    TMP.mkdir(exist_ok=True)
    path=TMP/'zero35-words.txt'
    tables(path)
    check(path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
