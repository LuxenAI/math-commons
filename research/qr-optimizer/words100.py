"""Check the direct forward parser with 100 retained bits. See WORDS100.md."""
from pathlib import Path
from subprocess import check_output, run

from cuts import proofs
from emit import render, stream
from larger import TMP, tables
from mappings import CODECS, units
from optimize import certify
from projection import floor
from queue_words import catalogue, positive
from round_witness import cost, finish


def fixture(p):
    """Insert an identity rotation of the pending queue into the 374-bit example."""
    g = bytes.fromhex('a1b1a7a2bfb2d5e9a7b7a8a6a7b7a1a7a6a7')
    s = bytes.fromhex('a1a4a1a7')
    tail = bytes.fromhex('b2c088a1d0d088a1d0a3a1d3b1c1d19f')
    entry = bytes.fromhex('b7a1a7a6a7')
    body = [(29, 4, g), (p, 4, entry), (30, 13, s), (22, 4, tail)]
    strict = list(map(bytes.fromhex, 'a1 b1 a7a2 bfb2 d5 e9 a7b7 a8 a6a7'.split()))
    strict += [bytes([b]) for b in entry] + [b'\xb7', b'\xa1\xa7']
    strict += finish(bytes.fromhex('a6a7a1a4a1a7'), tail, 6)
    q, mask, hit, text, steps = b'', 0, False, '', []
    for page, mode, y in body:
        codec = 'euc_kr' if page == 30 else CODECS[page]
        for c in y.decode(codec):
            x, new = strict[len(text)], c.encode(codec)
            M = sum(1 << e for e, unit in units(c).items() if unit == x)
            assert M and (q+new).startswith(x) and (q or not text)
            if len(text) in (9, 14):
                assert q == entry
            fees = (int(mode==13), int(mode==4), cost(c,x),
                    int(len(x)==2 and bool(1<<20 & M)), int(bool(mask & M)))
            steps.append(((q.hex(), page, mode, int(hit), mask), fees))
            mask = (mask & M) or M
            text += c
            q = (q+new)[len(x):]
            hit |= page == 30 and c == '·'
    raw = b''.join(strict)
    assert not q and raw == b''.join(y for _, _, y in body)
    assert [sum(f) for f in zip(*(u for _,u in steps))] == [2,30,10,0,8 if p==20 else 9]
    assert len(stream(5, body)) == 438 and render(text, raw, 'Q', 5, body)
    dest = Path('out/words100')
    dest.mkdir(exist_ok=True, parents=True)
    for expanded in [False, True]:
        v, plan, png = certify(text, raw, 'Q', expanded)
        assert (v, plan.bits) == ((5,438) if expanded else (9,920 if p==20 else 896))
        assert next(proofs(text, raw, expanded))['bits'] == plan.bits
        if expanded:
            assert floor(text, raw, 0) == plan.bits
        tag = 'expanded' if expanded else 'strict'
        (dest/f'{p}-Q-{tag}.png').write_bytes(png)
        print('Rotation on', p, 'expanded', expanded, v, 'Q', plan.bits, 'bits, both readers')
    for i in range(10,17):
        q, _, _, hit, mask = steps[i][0]
        _, page, mode, *_ = steps[i-1][0]
        j = 76 if page == 30 else 48
        fees = tuple(map(sum, zip(*(f for _,f in steps[i:]))))
        yield (q, j, page, mode, hit, *fees, mask), True


PROBE = r"""
#define main narrow_driver
#include "narrow_l.cpp"
#undef main
int main(int argc,char** argv) {
    Tight f(false);
    string x,y;
    int p,m,hit;
    Mask mask;
    ifstream in(argv[1]);
    while (in>>x>>y>>p>>m>>mask>>hit)
        if (p && (p<=24 || p==30) && (m!=4 || y.size()==2))
            f.add({unhex(x),unhex(y),mask,p,m==4,bool(hit)},m);
    if (!in.eof()) return 1;
    auto& t=f.queueWords;
    auto visit=[&](auto&& self,int i,int a)->void{
        for(auto& w:t.trie[i].edges)
            cout<<a<<" "<<w.mask<<" "<<w.d<<" "<<w.k<<" "<<w.dot<<"\n";
        for(int c=0;c<256;c++) if(int q=t.trie[i].next[c]) self(self,q,256*a+c);
    };
    visit(visit,25,0);
    cout<<"END\n";
    int j,n,b,d,k,u;
    while(cin>>x>>j>>p>>m>>hit>>n>>b>>d>>k>>u>>mask) {
        Tight::State s;
        s.headers=j; s.page=p; s.mode=m; s.marked=hit; s.mask=mask; s.t=1;
        f.lim={100,n,0,b,1,u,d,k,0,1};
        auto r=unhex(x);
        cout.put('0'+f.allows100(r,s));
    }
    if(!cin.eof()) return 2;
    Tight::State s;
    s.headers=48; s.page=20; s.mode=4;
    f.lim={100,1,0,5,0,0,4,4,0,1};
    if(f.allows100(unhex("b7"),s)) return 3;
    f.lim.t=1;
    if(!f.allows100(unhex("b7"),s)) return 4;
    f.lim.t=0;
    f.reverse=true;
    if(!f.allows100(unhex("b7"),s)) return 5;
    f.reverse=false;
    for(int i:{0,2,3,4,5,6}){
        f.lim.full=i;
        if(!f.allows100(unhex("b7"),s)) return 6;
    }
    return 0;
}
"""


def verify():
    TMP.mkdir(exist_ok=True)
    path, exe = TMP/'words100-transitions.txt', TMP/'words100-probe'
    tables(path)
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
             '-DQR_QUEUE_WORDS','-DQR_WORDS100']
    run(['g++','-std=c++20','-O1','-I.',*flags,'-fmax-errors=3','-x','c++','-','-o',exe],
        input=PROBE.encode(), check=True)
    words, _, _ = catalogue(path)
    expected = {(int.from_bytes(x,'big'),*rule) for (p,x,y),rule in words.items()
                if p==20 and len(y)==1}
    tests = []
    for (q,j,p,hit,*budget),ok in positive(words):
        if j != 104:
            mode = 13 if p==30 else 8 if p==20 else 4
            tests.append(((q,j-4,p,mode,hit,*budget),ok))
    for p in (3,20):
        tests += list(fixture(p))
    tests += [(('b7eda7',76,30,13,0,1,10,4,6,0,0),True),
              (('b7eda7',76,30,13,0,1,9,4,6,0,0),False),
              (('b7eda7',76,30,13,0,1,36,3,6,1,0),False),
              (('b7eda7',76,30,13,0,1,37,3,6,1,0),True)]
    data = ''.join(' '.join(map(str,t))+'\n' for t,_ in tests)
    out = check_output([exe,path],input=data.encode())
    rules, results = out.split(b'END\n')
    assert {tuple(map(int,row.split())) for row in rules.splitlines()} == expected
    for (item,ok),result in zip(tests,results,strict=True):
        assert result==48+ok, (item,ok,result)
    print(len(expected),'halfwidth trie entries,',len(tests),'C++ controls')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
