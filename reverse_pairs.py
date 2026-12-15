"""Compare both C++ reverse suffix tables with checked Python distances."""
from array import array
from collections import defaultdict
from math import inf
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from pathlib import Path

from pair_l import PAGES, TMP, checked_distances, tables


PROBE = r'''
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main

int main() {
    Tight rt(true);
    string x,y;
    int page,mode,hit;
    Mask mask;
    while (cin>>x>>y>>page>>mode>>mask>>hit) {
        if (page>24) continue;
        Edge e{unhex(x),unhex(y),mask,page,mode==4,bool(hit)};
        reverse(e.x.begin(),e.x.end());
        reverse(e.y.begin(),e.y.end());
        rt.add(e,mode);
    }
    if (!cin.eof()) return 2;
    rt.buildReversePrices();
    for (int p=3;p<=24;p++) {
        if (p==19 || p==20) continue;
        for (int offset:{0,25}) {
            auto& v=rt.reverseBounds.at(p+offset);
            cout.write((char*)v.one.data(),v.one.size()*sizeof(int));
            cout.write((char*)v.pairDist.data(),v.pairDist.size()*sizeof(int));
        }
    }
    return cout ? 0:3;
}
'''


def distances(path, probe=PROBE):
    with TemporaryDirectory(dir=TMP) as work:
        exe = Path(work)/'pairs'
        run(['g++', '-std=c++20', '-O1', '-DQR_SHORT', '-DQR_HIGH',
             '-DQR_WIDTH', '-DQR_ROUND', '-DQR_REVPAIR', '-x', 'c++',
             '-', '-I.', '-o', str(exe)], input=probe.encode(), check=True)
        with path.open('rb') as source:
            return array('i',check_output([str(exe)],stdin=source))


def compare(path):
    rules=defaultdict(list)
    unmarked=[]
    crossings=[]
    with path.open() as rows:
        for line in rows:
            a,b,pg,mode,label,hit=line.split()
            page,mask=int(pg),int(label)
            if page not in (*PAGES,0):
                continue
            x,y=bytes.fromhex(a),bytes.fromhex(b)
            assert mode=='4' and hit=='0' and len(y)==1 and y[0]>=128 and len(x)<=3
            native=0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa
            h=len(x)==2 and native and bool(mask&(1<<29))
            k=len(x)==2 and bool(mask&(1<<20))
            d=len(x)-1-h-k
            assert d>=0
            x=x[::-1]
            price=128*d+1
            if not page:
                assert y!=b'\x83'
                if y in x[1:]:
                    unmarked.append((x,y[0],price))
                continue
            rules[page].append((x,y[0],price))
            if len(x)==3 and x[1]==y[0]:
                crossings.append(page)
                rules[page].append((x[:2],y[0],price))
    assert unmarked==[(b'\x83\xc3',0xc3,129)] and sorted(crossings)==[13,16,16]
    assert set(rules)==set(PAGES)
    actual=distances(path)
    i=0
    # The C++ loop also initializes the empty slot 14.
    for page in (*range(3,19),*range(21,25)):
        for extra in ([],unmarked):
            one,pairs=checked_distances(rules[page]+extra)
            for c in range(256):
                assert min(10**8,one[c])==actual[i+c],(page,c)
            i+=256
            for j in range(131072):
                key=j//512,(j//2)%256,bool(j%2)
                assert min(10**8,pairs.get(key,inf))==actual[i+j],(page,key)
            i+=131072
    assert i==len(actual)==5253120
    print('Verified',i,'reverse distances with and without the unmarked terminal')


def verify():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as work:
        path=Path(work)/'transitions.txt'
        tables(path)
        compare(path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
