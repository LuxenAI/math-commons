"""Check the full 104-bit forward dispatch. See FORWARD_GUARD.md."""
from subprocess import run

from forward_m import witness
from larger import TMP, tables
from mappings import CODECS


def layouts(path):
    labels = set()
    hanzi = set()
    for line in path.read_text().splitlines():
        a, b, page, mode, mask, hit = line.split()
        p, m = int(page), int(mode)
        if not p:
            continue
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        if p == 29 and m == 13:
            assert len(y) == 2 and min(y) >= 128 and 1 <= len(x) <= 3
            if x == y:
                assert int(mask) & (1 << 29)
            hanzi.add((x, y))
        if (p, m) in ((26,4), (29,13), (30,13)) or 3 <= p <= 24 and p != 20:
            assert min(y) >= 128
        labels.add((p, m))
    assert all(chr(c).encode(codec) == bytes([c])
               for codec in CODECS.values() for c in range(128))

    # Keep all assignments separate. Even the labels that cannot be
    # first or last remain available in the interior.
    shapes = set()

    def grow(word, j):
        p, m = word[-1]
        if j == 104:
            if 3 <= p <= 24 and p != 20 and (30,13) in word:
                shapes.add(word)
            return
        for t, n in labels:
            if (t,n) == (p,m):
                continue
            price = j + (16 if n == 13 else 12) + 12*(p != t)
            if price <= 104:
                grow(word+((t,n),), price)

    grow(((26,4),), 24)
    expected = {((26,4), first, second, (c,4))
                for first, second in (((29,13),(30,13)), ((30,13),(29,13)))
                for c in CODECS if 3 <= c <= 24 and c != 20}
    assert shapes == expected and len(shapes) == 38
    print('38 layouts with endpoints UTF-8 and C at 104, two orders on 19 pages')

    # The first high segment is ordinary Hanzi when t=0 and it is
    # on page 29. Neither sign of departure can return to alignment.
    base = {x[2:] for x,y in hanzi if len(x)>2 and x.startswith(y)}
    expanded = {y[1:] for x,y in hanzi if len(x)==1 and y.startswith(x)}
    assert base == {b'\x82'} and all(y[:1] not in base for _,y in hanzi)
    assert expanded == {b'\xa6', b'\xae', b'\xb1'}
    pending = {x[:1] for x,y in hanzi if len(x)==3 and x.endswith(y)}
    seen = set()
    while pending:
        r = pending.pop()
        if r in seen:
            continue
        assert r[-1] >= 128
        seen.add(r)
        for x,y in hanzi:
            if len(x+r) > 2 and (x+r).endswith(y):
                pending.add((x+r)[:-2])
    assert seen == {b'\xe4', b'\xd1'} and expanded.isdisjoint(seen)
    print('Hanzi departures 82 and A6, AE, B1. Only D1 and E4 can realign')


PROBE = r"""
#define main narrow_driver
#include "narrow_l.cpp"
#undef main
int main() {
    Tight f(false);
    f.precise=true;
    int count=0;
    for (int ascii: {0,1,2,9,21})
    for (int h=1;h<=35;h++) for(int n=1;n<=h;n++)
    for (int u=0;u<=8;u++) for(int used=0;used<=u;used++) {
        f.lim={104,h,1,29,0,u,6,8,ascii,1};
        f.initialPage=29;
        int required=max(0,h-n-1);
        if(f.forwardM(22,104,n,used)!=(used+required>u)) return 1;
        f.lim.t=1;
        if(f.forwardM(22,104,n,used)) return 2;
        f.initialPage=26;
        if(!f.forwardM(22,104,n,used)) return 3;
        count++;
    }
    for(int p: {20,26,28,29,30}) if(f.forwardM(p,104,1,0)) return 4;
    for(int flag: {0,3,6}){
        f.lim.full=flag;
        if(f.forwardM(22,104,1,0)) return 5;
    }
    f.lim.full=1;
    if(f.forwardM(22,80,1,0)) return 6;
    f.precise=false;
    if(f.forwardM(22,104,1,0)) return 7;
    f.precise=true;
    f.reverse=true;
    if(f.forwardM(22,104,1,0)) return 8;
    f.reverse=false;
    f.initialPage=28;
    if(f.forwardM(22,104,1,0)) return 9;
    cout<<count<<" endpoint budgets and out-of-scope cases checked"<<endl;
}
"""


def guard():
    exe = TMP/'forward-guard-probe'
    run(['g++','-std=c++20','-O1','-I.','-DQR_SHORT','-DQR_HIGH',
         '-DQR_WIDTH','-DQR_ROUND','-DQR_FORWARD_M=547','-DQR_MIDDLE=1728',
         '-DQR_NARROW=1457','-x','c++','-','-o',exe], input=PROBE.encode(), check=True)
    run([exe], check=True)


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'forward-guard-transitions.txt'
    tables(path)
    layouts(path)
    guard()
    witness()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
