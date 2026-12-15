"""Replay the full 104-bit forward queue cuts. See WORDS104.md."""
from pathlib import Path
from subprocess import check_output, run

from cuts import proofs
from emit import render, stream
from forward_guard import layouts
from larger import TMP, tables
from mappings import CODECS, units
from optimize import certify
from projection import floor
from queue_words import catalogue, positive
from round_witness import cost, finish


def shapes(path):
    """Use actual page and mode labels, allowing crossings on either side."""
    labels, first, last = set(), set(), set()
    for row in path.read_text().splitlines():
        a, b, page, mode, mask, hit = row.split()
        p, m = label = int(page), int(mode)
        if not p:
            continue
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        labels.add(label)
        if x in y[:-1]:
            first.add(label)
        if y in x[1:]:
            last.add(label)
        if p == 29:
            assert len(y) == 2
    codes = {(26,4):'F', (28,4):'T', (29,4):'G', (29,13):'H',
             (30,13):'S', (20,8):'K', (20,4):'B'}
    code = lambda label: codes.get(label, 'C')
    assert set(map(code, first)) == set('FGTHS')
    assert set(map(code, last)) == set('BGHC')
    before, middle, after, dead = [set() for _ in range(4)]

    def visit(prev, word, prices):
        p, _ = prev
        if prices[-1] == 104:
            if prev not in last or 'S' not in word[1:-1]:
                return
            i = word.rindex('S')
            # Since an initial S has no immediate continuation, the
            # marked S is unique. Allow several dots within this group.
            assert word[1:].count('S') == 1
            if set(word[i+1:]) <= set('BK') or set(word[i+1:]) <= set('HG'):
                dead.add(word)
                return
            for k, (label, price) in enumerate(zip(word, prices, strict=True)):
                if price == 40:
                    before.add(word)
                if price == 92:
                    assert label != 'K'
                if price == 52 and k < i or price == 80 and label == 'S':
                    assert word[k+1:] == ('SC' if k < i else 'C')
                    if price == 52 and label == 'H':
                        assert word[0] in 'FT'
                    middle.add(word)
                if price in (80, 104) and label in 'FGBTC' and k > i:
                    assert not set(word[k:]) & set('HKS')
                    after.add(word)
            return
        for nxt in labels - {prev}:
            u, m = nxt
            step = prices[-1] + (16 if m == 13 else 12) + 12*(u != p)
            if step <= 104:
                visit(nxt, word+code(nxt), prices + (step,))

    for label in first:
        visit(label, code(label), (28 if label[1]==13 else 24,))
    assert before == {'GHGSC'}
    print('Survivors at 40', *before)
    print('Direct endings', *sorted(middle))
    print('Ending on Byte', *sorted(after))
    print('Impossible exits include', *sorted(dead & {'GHSKB','HGSKB','HSBKB'}))


def split():
    """An actual G H G S C route via the 374-bit fixture."""
    x = bytes.fromhex
    g = x('a1b1a7a2bfb2d5e9a7b7a8a6a7b7a1a7a6a7')
    s = x('a1a4a1a7')
    tail = x('b2c088a1d0d088a1d0a3a1d3b1c1d19f')
    body = ((29,4,g[:4]), (29,13,g[4:8]), (29,4,g[8:]), (30,13,s), (22,4,tail))
    strict = list(map(x, 'a1 b1 a7a2 bfb2 d5 e9 a7b7 a8 a6a7 b7 a1a7'.split()))
    strict += finish(x('a6a7a1a4a1a7'), tail, 6)
    q, text, hit, mask, rows = b'', '', False, 0, []
    for (page, mode, y), j in zip(body, (24,40,52,80,104), strict=True):
        codec = 'euc_kr' if page == 30 else CODECS[page]
        for c in y.decode(codec):
            a, b = strict[len(text)], c.encode(codec)
            v = sum(1 << e for e, unit in units(c).items() if unit == a)
            assert v and (q+b).startswith(a) and (q or not text)
            fees = int(mode==13), int(mode==4), cost(c, a), int(len(a)==2 and bool(1<<20 & v))
            fees += (int(bool(mask & v)), (len(b)-1)*int(mode==4))
            mask = (mask & v) or v
            text += c
            q = (q+b)[len(a):]
            hit |= page == 30 and c == '·'
            rows.append(((q.hex(),j,page,mode,int(hit),mask),fees))
    raw = b''.join(strict)
    assert not q and raw == g+s+tail
    out = Path('out/words104')
    out.mkdir(parents=True, exist_ok=True)
    assert len(stream(5,body)) == 396
    (out/'split.png').write_bytes(render(text, raw, 'Q', 5, body))
    for expanded in [False, True]:
        v, plan, png = certify(text, raw, 'Q', expanded)
        (out/('expanded.png' if expanded else 'strict.png')).write_bytes(png)
        assert (v, plan.bits) == ((4,374) if expanded else (8,856))
        assert next(proofs(text, raw, expanded))['bits'] == plan.bits
        if expanded:
            assert floor(text, raw, 0) == plan.bits
    print('Both readers at Q, strict v8 856, expanded v4 374, split v5 396')
    for i, (state, _) in enumerate(rows[:-1]):
        n,b,d,k,u,t = map(sum, zip(*(f for _,f in rows[i+1:])))
        yield (*state, n,b,d,k,u,t), True


def examples(words):
    for (q,j,page,dot,n,b,d,k,u,mask),ok in positive(words):
        mode = 13 if page==30 else 8 if page==20 else 4
        yield (q,j,page,mode,dot,mask,n,b,d,k,u,0), ok
        if j != 80 or dot or mask:
            continue
        # Prepend one true ordinary Hanzi or halfwidth step. It rotates
        # its own strict bytes from the head to the tail. Allow one join.
        r = bytes.fromhex(q)
        for p, m, size in ((29,13,2), (20,4,1)):
            x = r[-size:]
            if (p,x,x) in words:
                entry = x + r[:-size]
                assert entry+x == x+r
                yield (entry.hex(),52,p,m,0,0,n+(m==13),b+(m==4),d,k,u+1,0), True
    yield from split()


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
        if (p && (p<=24 || p==30 || p==29) && (m!=4 || y.size()==2))
            f.add({unhex(x),unhex(y),mask,p,m==4,bool(hit)},m);
    if (!in.eof()) return 1;
    auto& trie=f.queueWords.trie;
    auto visit=[&](auto&& self,int i,int a)->void{
        for(auto& w:trie[i].edges)
            cout<<a<<" "<<w.mask<<" "<<w.d<<" "<<w.k<<" "<<w.dot<<"\n";
        for(int c=0;c<256;c++) if(int q=trie[i].next[c]) self(self,q,256*a+c);
    };
    visit(visit,29,0);
    cout<<"END\n";
    int j,n,b,d,k,u,t;
    while(cin>>x>>j>>p>>m>>hit>>mask>>n>>b>>d>>k>>u>>t) {
        Tight::State s;
        s.headers=j; s.page=p; s.mode=m; s.marked=hit; s.mask=mask; s.t=1;
        f.lim={104,n,n,b,1+t,u,d,k,0,1};
        auto r=unhex(x);
        cout.put('0'+f.allows104(r,s));
    }
    if(!cin.eof()) return 2;
    Tight::State s;
    s.headers=40; s.page=29; s.mode=4; s.t=1;
    f.lim={104,2,0,15,2,0,19,0,1,1};
    auto ok=[&](string q="b7"){return f.allows104(unhex(q),s);};
    if(ok()) return 3;
    f.lim.d++;
    if(!ok()) return 4;
    f.lim.d--;
    for(int flag:{0,2,3,4,5,6}) {
        f.lim.full=flag;
        if(!ok()) return 5;
    }
    f.lim.full=1;
    f.reverse=true;
    if(!ok()) return 6;
    f.reverse=false;
    s.mode=13;
    if(!ok()) return 7;
    s.t=2;
    if(ok()) return 8;
    s.headers=92; s.page=20; s.mode=8; s.marked=true;
    if(ok()) return 9;
    for(int price:{80,104}){
        s.headers=price; s.mode=4;
        if(ok()) return 10;
        f.lim.u=1;
        if(!ok()) return 11;
        f.lim.u=0;
    }
    s.headers=52; s.marked=false; f.lim.d=2;
    if(ok() || !ok("81a740")) return 12;
    s.mode=8;
    if(!ok()) return 13;
    f.lim.ascii=0;
    if(ok()) return 14;
    return 0;
}
"""


def verify():
    TMP.mkdir(exist_ok=True)
    path, exe = TMP/'words104-transitions.txt', TMP/'words104-probe'
    tables(path)
    shapes(path)
    layouts(path)
    words, _, _ = catalogue(path)
    expected = {(int.from_bytes(x,'big'), *v) for (p,x,y),v in words.items() if p==29}
    tests = list(examples(words))
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND',
             '-DQR_QUEUE_WORDS','-DQR_WORDS104']
    run(['g++','-std=c++20','-O1','-I.',*flags,'-x','c++','-','-o',exe],
        input=PROBE.encode(), check=True)
    data = ''.join(' '.join(map(str,t))+'\n' for t,_ in tests)
    out = check_output([exe,path],input=data.encode())
    rules, results = out.split(b'END\n')
    assert {tuple(map(int,row.split())) for row in rules.splitlines()} == expected
    for (item,ok),result in zip(tests,results,strict=True):
        assert result==48+ok, (item,ok,result)
    print(len(expected),'ordinary Hanzi trie entries,',len(tests),'C++ controls')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
