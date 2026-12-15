"""Check mixed-byte one- and two-page prices. See TWO_END.md."""
from array import array
from collections import defaultdict
from math import inf
from subprocess import run,check_output
from larger import TMP,tables
from mappings import alphabet,units,HANZI
from pair_l import PAGES,catalogue,checked_distances

PROBE = r"""
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main
int main(int argc,char**) {
    bool rev=argc==2;
    Tight task(rev);
    string x,y;
    int p,m,dot;
    Mask v;
    while(cin>>x>>y>>p>>m>>v>>dot) if ((p>=3 && p<=18) || (p>=21 && p<=24)) {
        Edge e{unhex(x),unhex(y),v,p,m==4,bool(dot)};
        if(rev) {
            reverse(e.x.begin(),e.x.end());
            reverse(e.y.begin(),e.y.end());
        }
        task.add(e,m);
    }
    if (!cin.eof()) return 2;
    task.buildEnds();
    for(int p=3;p<=24;p++) if(p!=14 && p!=19 && p!=20)
        for(auto* b:{&task.singleEnd[p],&task.twoEnd[p]}) {
            cout.write((char*)b->one.data(),256*sizeof(int));
            cout.write((char*)b->pairDist.data(),131072*sizeof(int));
        }
    return cout ? 0:3;
}
"""

def leads(sign):
    """All multibyte terminal residuals including strict crossings.

    Any shortening already uses two d, forcing zero-d predecessors.
    Subtract a complete y from the back of x+q, even if |y|>|q|.
    """
    terminal=defaultdict(set)
    rules=defaultdict(set)
    for c,words in alphabet():
        if c.isascii():continue
        data=units(c)
        for x in words:
            d=len(x)-1-(len(x)==2 and x in (data.get(20),HANZI.get(c)))
            x=x[::sign]
            for p,y in data.items():
                if p not in (20,26,28,29):continue
                y=y[::sign]
                if len(x)>len(y):
                    assert d==2
                    for i in range(1,len(x)-len(y)+1):
                        if x[i:i+len(y)]==y:terminal[p].add(x[:i])
                if not d:rules[p].add((x,y))
    assert set(terminal)=={20,29}
    result=set()
    for p,start in terminal.items():
        seen=set(start); todo=list(seen)
        while todo:
            q=todo.pop()
            for x,y in rules[p]:
                if len(x)+len(q)>len(y) and (x+q).endswith(y):
                    r=(x+q)[:-len(y)]
                    if r not in seen:
                        seen.add(r);todo.append(r)
        expected={1:{29:{'e4'},20:{'ef','efbd','bdef','f1'}},
                  -1:{29:{'82'},20:{'af','bd'}}}
        assert {q.hex() for q in seen}==expected[sign][p]
        print('Closure',sign,p,sorted(q.hex() for q in seen))
        result.update(seen)
    return result

def check(path,sign,exe,pages):
    terms=defaultdict(set)
    steps=defaultdict(set)
    for p,rows in pages.items():
        for x,y,d in rows:
            a=x[::sign]
            cost=128*d+1
            steps[p].add((a,y[0],cost))
            terms[p].add((a,y[0],cost))
            if len(a)==3 and a[1]==y[0]:
                terms[p].add((a[:2],y[0],cost))
    # Any choice of the final page is allowed independently per mark.
    single=[inf]*256
    pairs={}
    for q in leads(sign):
        assert len(q)<=2
        for c in q:
            single[c]=256
        if len(q)==2:
            pairs[q[0],q[1],False]=pairs[q[1],q[0],True]=256
    with path.open('rb') as f:
        data=array('i',check_output([exe] if sign==1 else [exe,'reverse'],stdin=f))
    stride=256+131072
    assert len(data)==2*stride*len(PAGES)
    for idx,p in enumerate(sorted(PAGES)):
        one,two=checked_distances(terms[p])
        single=[min(a,b) for a,b in zip(single,one,strict=True)]
        for key,v in two.items():
            pairs[key]=min(pairs.get(key,inf),v)
        i=2*idx*stride
        assert min(data[i:i+stride])>=0
        assert all(a<=b for a,b in zip(data[i:i+256],one,strict=True))
        assert all(data[i+256+512*a+2*b+w]<=v for (a,b,w),v in two.items())
    # Check each switch and each edge inequality on the preceding
    # page, with every possible neighbour including all low bytes.
    for idx,p in enumerate(sorted(PAGES)):
        i=(2*idx+1)*stride
        one=data[i:i+256]
        two=data[i+256:i+stride]
        assert min(one)>=0 and min(two)>=0 and all(a<=b for a,b in zip(one,single,strict=True))
        assert all(two[512*i+2*j+w]<=v for (i,j,w),v in pairs.items())
        for x,y,fee in steps[p]:
            assert all(one[i]<=fee+one[y] for i in x)
            for i,j in zip(x,x[1:]):
                assert two[512*i+2*j]<=fee+one[y]
            if len(x)>1:
                assert two[512*x[-1]+2*x[0]+1]<=fee+one[y]
            for a in range(256):
                assert two[512*x[-1]+2*a]<=fee+two[512*y+2*a+1]
                assert two[512*a+2*x[0]+1]<=fee+two[512*a+2*y]
    print('Verified',len(PAGES),'single and mixed pages at',len(data),'entries in orientation',sign,flush=True)

def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'two-end-words.txt'
    tables(path)
    _,pages=catalogue(path)
    exe=TMP/'two-end-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
         '-DQR_REVPAIR','-DQR_SPAN35','-DQR_TWOEND','-I.','-x','c++','-','-o',exe],input=PROBE.encode(),check=True)
    for sign in (1,-1):check(path,sign,exe,pages)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
