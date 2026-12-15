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

    Any shortening uses two d. Permit two more earlier units.
    Subtract a complete y from the back of x+q, even if |y|>|q|.
    """
    terminal=defaultdict(list)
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
                        if x[i:i+len(y)]==y:terminal[p].append((x[:i],d))
                rules[p].add((x,y,d))
    assert set(terminal)=={20,29}
    expected={
        1:{29:{'e4':2,'d1':3},20:{'ef':2,'efbd':2,'bdef':2,'f1':2,'efbdbdef':4,'e588':4}},
        -1:{29:{'82':2},20:{'af':2,'bd':2,'afbdef':4,'bdbdef':4}}}
    result={}
    for p,todo in terminal.items():
        best={}
        while todo:
            q,d=todo.pop()
            if d>=best.get(q,5):
                continue
            best[q]=d
            if q[-1]<128:
                todo.append((q[-1:]+q[:-1],d))
            for x,y,k in rules[p]:
                if d+k<=4 and len(x)+len(q)>len(y) and (x+q).endswith(y):
                    todo.append(((x+q)[:-len(y)],d+k))
        assert {q.hex():d for q,d in best.items()}==expected[sign][p]
        print('Closure',sign,p,sorted((q.hex(),d) for q,d in best.items()))
        for q,d in best.items():
            result[q]=min(d,result.get(q,5))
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
    for q,d in leads(sign).items():
        for c in q:
            single[c]=min(single[c],128*d)
        if len(q)>1:
            keys=[(a,b,False) for a,b in zip(q,q[1:])]
            for key in keys+[(q[-1],q[0],True)]:
                pairs[key]=min(pairs.get(key,inf),128*d)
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
