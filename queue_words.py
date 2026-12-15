"""Check full forward 104-bit queue tests. See QUEUE_WORDS.md."""
from subprocess import check_output, run

from dot_source import example
from emit import render, stream
from forward_guard import layouts
from larger import TMP, tables
from native_room import HIGH, HIGH_CASES, MIXED, MIXED_CASES
from pair_l import DOT
from phase_prices import check as check_phases
from round_witness import finish


def catalogue(path):
    words, trie, pairs = {}, set(), bytearray(65536)
    first, last, labels, exits = set(), set(), set(), set()
    for row in path.read_text().splitlines():
        a, b, p, m, mask, hit = row.split()
        p, m, mask, hit = map(int, (p, m, mask, hit))
        if not p or (m == 4 and len(b) != 2):
            continue
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        h = len(x) == 2 and bool(mask & 1 << 29) and (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
        k = int(len(x) == 2 and bool(mask & 1 << 20))
        d = len(x)-1-h-k
        assert not (h and k) and 1 <= len(x) <= 3
        assert len(x) < 3 or (x[0] >> 4 == 14 and all(c >> 6 == 2 for c in x[1:]))
        assert len(y) == 1 + (m != 4) and (min(y) >= 128 or (p, m) == (20, 8))
        assert not hit or (p == 30 and y == DOT and not (h or k))
        if len(y) > len(x) and y.startswith(x):
            first.add((p, m))
        if y in x[1:]:
            last.add((p, m))
            assert not (h or k)
        labels.add((p, m))
        if p == 30:
            assert m == 13 and x[0] not in (174, 177)
            if x == y:
                assert mask & 1 << 29
            elif x.startswith(y) or y.startswith(x):
                exits.add((x, y))
        if m == 4 and len(x) == 2:
            i = int(a, 16)
            pairs[i] = max(pairs[i], 2-d)
        if p not in (29, 30) and p >= 25:
            raise AssertionError((p, m))
        value = mask, d, k, hit
        assert words.setdefault((p, x, y), value) == value
        if p != 29 and (p, m) != (20, 4):
            trie.add((p, int(a, 16), *value))

    assert exits == {(b'\xa1', b'\xa1\xae'), (b'\xa1', b'\xa1\xb1')}
    assert first == {(29, 13), (30, 13)}
    assert all(m == 4 or (p, m) in first | {(20, 8)} for p, m in labels)
    key = {(29, 13): 'H', (30, 13): 'S', (20, 8): 'K', (20, 4): 'B'}
    shapes = set()

    def grow(seq, j):
        if j == 104:
            if seq[-1] in last and (30, 13) in seq[1:]:
                shapes.add(''.join(key.get(label, 'C') for label in seq))
            return
        for p, m in labels - {seq[-1]}:
            price = j + (16 if m == 13 else 12) + 12*(p != seq[-1][0])
            if price <= 104:
                grow(seq+((p, m),), price)

    for start in first:
        grow((start,), 28)
    assert shapes == set('HBSC HBSB HCSC HCSB HKSC HKSB SBSC SBSB SCSC SCSB SKSC SKSB '
                         'HSBC HSCB HSCC HSKC HSBKB'.split())
    print('Full t=0 layouts', *sorted(shapes))
    return words, trie, pairs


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
    cout.write((const char*)t.pair.data(), t.pair.size());
    auto visit=[&](auto&& self,int page,int i,int a)->void{
        for(auto& w:t.trie[i].edges)
            cout<<page<<" "<<a<<" "<<w.mask<<" "<<w.d<<" "<<w.k<<" "<<w.dot<<"\n";
        for(int c=0;c<256;c++) if(int q=t.trie[i].next[c]) self(self,page,q,256*a+c);
    };
    for(int i=1;i<=30;i++) visit(visit,i,i,0);
    cout<<"END\n";
    int j,n,b,d,k,u;
    while(cin>>x>>j>>p>>hit>>n>>b>>d>>k>>u>>mask) {
        Tight::State s;
        s.headers=j;
        s.page=p;
        s.mode=p==20 ? 8:(p==30 ? 13:4);
        s.marked=hit;
        s.mask=mask;
        f.lim={104,n,n,b,0,u,d,k,0,1};
        auto r=unhex(x);
        cout.put('0'+(f.allowsThroughS(r,s) && f.allowsEnding(r,s)));
    }
    if (!cin.eof()) return 2;
    Tight::State s;
    s.headers=80;
    s.page=22;
    s.mode=4;
    s.marked=true;
    f.lim={104,4,0,12,0,2,5,0,0,1};
    if(f.allowsEnding(unhex("a1"),s)) return 3;
    f.lim.u++;
    if(!f.allowsEnding(unhex("a1"),s)) return 4;
    s.headers=92;
    s.page=20;
    s.mode=8;
    f.lim.d=19;
    if(f.allowsEnding(unhex("a1"),s)) return 5;
    f.lim.d=20;
    if(!f.allowsEnding(unhex("a1"),s)) return 6;
    f.lim.d=19;
    for (int i:{0,2,3,4,6}) {
        f.lim.full=i;
        if(!f.allowsEnding(unhex("a1"),s)) return 7;
    }
    f.lim.full=1;
    f.lim.t=1;
    if(!f.allowsEnding(unhex("a1"),s)) return 8;
    f.lim.t=0;
    f.reverse=true;
    if(!f.allowsEnding(unhex("a1"),s)) return 9;
    return 0;
}
"""


def positive(words):
    """Pass each proper prefix of a true local path with its exact remaining budgets."""
    def path(q, steps, body, d):
        r = q
        for _, x, y in steps:
            assert (r+y).startswith(x)
            r = (r+y)[len(x):]
            assert r
        steps = steps + [(22, x, bytes([b])) for x, b in zip(finish(r, body, d), body, strict=True)]
        entry = q
        for initial in [0, (1 << 31)-1]:
            q, mask, marked, rows = entry, initial, False, []
            for p, x, y in steps:
                assert q
                v, cost, k, hit = words[p, x, y]
                common = v & mask
                j = 80 if p == 30 else 104 if p == 22 else 52
                rows.append(((q.hex(), j, p, int(marked)), (int(len(y)==2), int(len(y)==1),
                             cost, k, int(bool(common))), mask))
                mask = common or v
                marked |= hit
                assert (q+y).startswith(x)
                q = (q+y)[len(x):]
            assert not q
            for i, (state, _, mask) in enumerate(rows):
                prices = tuple(map(sum, zip(*(w for _, w, _ in rows[i:]))))
                yield (*state, *prices, mask), True
                if i and state[2] != rows[i-1][0][2]:
                    # Check immediately before opening the next label too.
                    yield (state[0], *rows[i-1][0][1:3], state[3], *prices, mask), True

    for table, cases in [(HIGH, HIGH_CASES), (MIXED, MIXED_CASES)]:
        for score, (entry, body) in enumerate(cases):
            q = bytes.fromhex(entry)
            prefix, mark, suffix = q.rpartition(DOT)
            assert mark and len(suffix) % 2 == 0
            steps = [(30, b'\xb7', DOT)] + [(30, suffix[i:i+2], suffix[i:i+2])
                                                for i in range(0, len(suffix), 2)]
            assert len(body)//2 == table.index(score)+9
            entry = b'\xb7'+suffix+prefix
            yield from path(entry, steps, bytes.fromhex(body), len(q)-score)
            if entry.endswith(b'\x81\xa7'):
                for x in map(bytes.fromhex, ('a245', 'e38092', '81a7')):
                    extended = [(20, x, entry[-2:])] + steps
                    yield from path(x+entry[:-2], extended, bytes.fromhex(body), len(q)-score)

    for d, start, mid, tail in [
            (4, 'a1a7a7', [(4, 'a1', 'b7'), (4, 'a7', 'a7'), (4, 'a7', 'a7'),
                           (30, 'b7', 'a1a4')], 'a7c088a7d088a7a3c2bb'),
            (5, 'a1a8', [(4, 'a1', 'b7'), (30, 'a8', 'a1a7'), (30, 'b7', 'a1a4'),
                         (30, 'a1', 'a1b1')], 'c088a7d088a7a3c2bb')]:
        text, raw, expanded = example(d)
        assert len(stream(3, expanded)) == (385 if d == 4 else 315)
        assert render(text, raw, 'L', 3, expanded)
        steps = [(p, bytes.fromhex(x), bytes.fromhex(y)) for p, x, y in mid]
        yield from path(bytes.fromhex(start), steps, bytes.fromhex(tail), d)


def endings(pairs):
    """Independent forward minimum-cost walks over fixed queue prefixes."""
    for size in range(1, 43):
        for pattern in ['808080', 'e5a1a7', '8440a7e6a1eca1', 'a1eca1a1d0', 'a7f8aee3a3a1']:
            q = (bytes.fromhex(pattern)*16)[:size]
            target = min(32, max(0, size-2))
            assert len(q) == size
            cost = [[0, 0]] + [[1000, 1000] for _ in range(size)]
            for i in range(target):
                moves = [(1, 2, 1)]
                w = pairs[int.from_bytes(q[i:i+2], 'big')]
                if w:
                    moves.append((2, 1, 2-w))
                if 224 <= q[i] <= 239 and all(
                        128 <= c < 192 for c in q[i+1:i+3]):
                    moves.append((3, 0, 1))
                for length, waste, plain in moves:
                    for j, value in enumerate((waste, plain)):
                        cost[i+length][j] = min(cost[i+length][j], cost[i][j]+value)
            a, b = map(min, zip(*cost[target:]))
            for m in range(1, 46):
                for d in (0, 3, 8, 15, 22):
                    expected = 2*m >= size+a and m+d >= size+1+b
                    yield (q.hex(), 104, 22, 1, 0, m, d, 0, 0, 0), expected


def verify():
    TMP.mkdir(exist_ok=True)
    path, exe = TMP/'queue-words-transitions.txt', TMP/'queue-words-probe'
    tables(path)
    flags = ['-DQR_SHORT', '-DQR_HIGH', '-DQR_WIDTH', '-DQR_ROUND', '-DQR_QUEUE_WORDS']
    run(['g++', '-std=c++20', '-O1', '-I.', *flags, '-x', 'c++', '-', '-o', exe],
        input=PROBE.encode(), check=True)
    layouts(path)
    check_phases(path)
    words, trie, pairs = catalogue(path)
    tests = list(positive(words))
    print(len(tests), 'local prefix checks including two reader-verified extensions')
    tests += list(endings(pairs))
    tests += [(('a1a8', 52, 4, 0, 1, 9, 5, 10, 10, 0), False),
              (('c3a1', 52, 4, 0, 3, 9, 5, 10, 10, 0), False),
              (('8080', 52, 4, 0, 0, 25, 19, 10, 10, 0), False)]
    data = ''.join(' '.join(map(str, t))+'\n' for t, _ in tests)
    out = check_output([exe, path], input=data.encode())
    assert out[:65536] == pairs
    rules, result = out[65536:].split(b'END\n')
    assert {tuple(map(int, line.split())) for line in rules.splitlines()} == trie
    assert len(result) == len(tests)
    for (t, expected), v in zip(tests, result, strict=True):
        assert v == 48+expected, (t, expected, v)
    print('65536 pair costs,', len(trie), 'projected rules,', len(tests), 'C++ controls checked')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
