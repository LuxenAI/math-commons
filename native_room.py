"""Sharp eligible-word ceilings for direct C exits. See NATIVE_ROOM.md."""
from array import array
from itertools import accumulate
from subprocess import check_output, run

from forward_swap import direct_exit, native_ceilings
from interval_controls import fixture
from larger import TMP, tables
from pair_l import DOT, PAGES, catalogue
from round_witness import finish


HIGH = [0, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 5, 6, 6]
MIXED = [0, 1, 2, 2, 3, 4, 4, 4, 5, 5, 6, 6, 6, 7, 7, 8, 8]


def ceilings(shared, pages):
    # Check the original high-only recurrence, including its combined
    # score and the lower bounds on d and C length from round_price.
    old, _ = direct_exit(shared, pages)
    assert list(map(int, old)) == HIGH
    mixed = [-1]*26
    for p in (7, 21, 22, 23):
        for wrap in (False, True):
            v = native_ceilings(pages[p], wrap, False, mixed=True)
            mixed = list(map(max, mixed, v))
    assert list(accumulate(mixed, max)) == [-1]*9 + MIXED
    assert all(h <= e <= i for i, (h, e) in enumerate(zip(HIGH, MIXED, strict=True)))
    print('Mixed native ceilings for 9 through 25 words', MIXED, flush=True)


def check_words(path):
    low, gains = set(), set()
    count = 0
    with path.open() as rows:
        for row in rows:
            a, b, p, m, mask, hit = row.split()
            p, m, mask, hit = map(int, (p, m, mask, hit))
            if not p:
                continue
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            h = bool(mask & (1 << 29)) and (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
            k = bool(mask & (1 << 20))
            assert not (len(x) == 2 and h and k)
            native = len(x) == 2 and (h or k)
            d = len(x) - 1 - native
            if min(y) < 128:
                low.add((p, m, len(y)))
            if len(x)-len(y) > d:
                assert p in PAGES and m == 4 and len(y) == 1 and native
                gains.add(p)
            if hit:
                assert p == 30 and y == DOT and len(x)-len(y) == d-1
            if any(x[i:i+len(y)] == y for i in range(1, len(x)-len(y)+1)):
                assert d >= 1
            count += 1
    assert low == {(20, 8, 2), (20, 4, 2), (28, 4, 2)}
    assert gains == set(PAGES)-{13} and count == 181938
    print(count, 'forward word inequalities checked', flush=True)


PROBE = r"""
#define main interval_control
#include "narrow_l.cpp"
#undef main
int main(int argc,char**) {
    if (argc==2) return interval_control();
    Tight f(false);
    string x,y;
    Mask mask;
    int p,m,hit;
    while (cin>>x>>y>>p>>m>>mask>>hit)
        if (p) f.add({unhex(x),unhex(y),mask,p,m==4,bool(hit)},m);
    if (!cin.eof()) return 1;
    cout.write((const char*)f.eligibleD.data(),f.eligibleD.size()*sizeof(Mask));
    auto check=[&](int j,int page,string q,int words,int d,bool marked,int t=0) {
        f.lim={100,7,0,words,t,0,d,6,3,1};
        Tight::State s;
        s.headers=j;
        s.page=page;
        s.mode=page==30 ? 13:4;
        s.marked=marked;
        return f.directRoom(q,s);
    };
    for(int low:{0,1}) for(int words=9;words<=25;words++) {
        int upper=-1;
        for(int v=0;v<=17;v++) {
            string q(v+3,char(0x80));
            if (low) q[0]=char(0x40);
            if (check(76,30,q,words,3,true)) upper=v;
        }
        cout.put(char(upper));
    }
    if (!check(76,30,unhex("a7a1a4a1b1"),9,5,true) ||
        check(76,30,unhex("a7a1a4a1b1"),9,4,true) ||
        !check(48,4,unhex("a1a8"),10,5,false) ||
        !check(76,30,unhex("b7aea1ec845fa7"),13,5,false) ||
        check(76,30,unhex("b7aea1ec845fa7"),12,5,false)) return 2;
    string r(5,char(0x80));
    if (!check(48,22,unhex("a1ec808080"),12,3,false) ||
        check(48,22,r,12,3,false) || check(24,26,r,12,3,false) ||
        !check(24,26,unhex("a1ec808080"),12,3,false)) return 3;
    if (check(48,20,r,13,3,false) || !check(48,20,r,13,3,false,1) ||
        !check(48,28,r,13,3,false) || check(48,29,r,13,3,false)) return 4;
    f.lim={100,2,0,8,0,0,6,0,0,1};
    if (!f.toDot(unhex("b7"),0,0) || f.toDot(unhex("808080"),0,0)) return 5;
    return cout ? 0:6;
}
"""


def check_cpp(path, pages):
    exe = TMP/'native-room-probe'
    flags = ['-DQR_SHORT', '-DQR_HIGH', '-DQR_WIDTH', '-DQR_ROUND', '-DQR_EXTRA',
             '-DQR_EXTEND', '-DQR_SINGLE', '-DQR_CONTROL', '-DQR_ONE', '-DQR_NATIVE_ROOM']
    run(['g++', '-std=c++20', '-O1', *flags, '-I.', '-x', 'c++', '-', '-o', exe],
        input=PROBE.encode(), check=True)
    with path.open('rb') as rows:
        data = check_output([exe], stdin=rows)
    masks = array('I', [0])*65536
    for p, rules in pages.items():
        for x, y, d in rules:
            if len(x) == 2 and d == 0:
                masks[int.from_bytes(x, 'big')] |= 1 << p
    assert data == masks.tobytes() + bytes(HIGH + MIXED)
    print('65536 native-pair masks, both C++ tables and branch controls checked', flush=True)
    sample = fixture('H350', set(path.read_text().splitlines()))
    result = check_output([exe, 'control'], text=True, input=sample)
    assert result.startswith('Terminal at ') and result.endswith('No terminal with zero excess\n')
    print('350-H with both readers', result.strip().replace('\n', ', '), flush=True)


# Entry queue and following ECI 22 payload, in increasing score order.
MIXED_CASES = (
    ('a7a1a4a1b1', 'c0a4a7d088a7a3c2a0'),
    ('a1eca7a1a4', 'a7c0a4a7d088a7a3c2a0'),
    ('ae847da7a1a4', 'a1ecc0a4a7d088a7a3c2a0'),
    ('aea1ec845fa7a1a4', 'aea7dec0a4a1ecd088a7a3c2a0'),
    ('8451aba1ec845fa7a1a4', 'd08ea7dec0a4a1ecd088a7a3c2a0'),
    ('847da1ec8440a7a1a4a1a1', 'eca7c0c0a4a1a7ded088a1eca3a7a3c2a0'),
    ('847da1ec8440a1eca1a4a1a1', 'eca7c0a7a1a4a1a7dec0a4a1ecd088a7a3c2a0'),
    ('8451abae847da1ec8440a1eca1a4', 'd08ea1eca7c0a7a1a4a1a7dec0a4a1ecd088a7a3c2a0'),
    ('ae847d84468451aba1ec845fa1eca1a4', 'a1eca8d08ea7dea7a1a4a7a3a1ecc0a4c2a7d088a7a3c2a0'),
)
HIGH_CASES = (
    ('a7a1a4a1b1', 'c0a4a7d088a7a3c2a0'),
    ('a1eca7a1a4', 'a7c0a4a7d088a7a3c2a0'),
    ('a1ec8481a7a1a4', 'a7efc0a4fdd088a7a3c2a0'),
    ('a1ec8481a1eca1a4', 'a7efa7a1a4fdc0a4fdd088a7a3c2a0'),
    ('eca1ecc0a1eca1a4a1a1', 'eca7c0a7a1a4a1a7dec0a4a1ecd088a7a3c2a0'),
    ('a1ecb2a1afa1ec8481a1eca1a4', 'a7b292a7efa7a1a4d092fdc0a4c2a7d088a7a3c2a0'),
    ('eca1ec81f7a1ec8481a7a1a4a1a1', 'eca7b6a7efc0a4a1a7d4fdd088a1e3a7a3b0c2b0b0c0d08f'),
)


def attain(shared, pages, table, examples):
    assert len(examples) == max(table)+1
    ds = []
    for score, (entry, body) in enumerate(examples):
        q, y = bytes.fromhex(entry), bytes.fromhex(body)
        assert len(y) == 9+table.index(score) and min(y) >= 128
        # Start with an explicit positive queue just before the dot.
        prefix, mark, suffix = q.rpartition(DOT)
        assert mark and len(suffix) % 2 == 0
        r = b'\xb7' + suffix + prefix
        steps = [(b'\xb7', DOT)]
        steps.extend((suffix[i:i+2],)*2 for i in range(0, len(suffix), 2))
        for a, b in steps:
            assert (a, b, 0) in shared and (r+b).startswith(a)
            r = (r+b)[len(a):]
            assert r
        assert q == r
        # Direct forward factorization checks every strict word and
        # positivity up to the exact alignment at the last step.
        d = len(q)-score
        words = finish(q, y, d)
        if table == HIGH:
            assert min(q) >= 128
        assert sum((x, bytes([b]), 0) in pages[22] and len(x) == 2
                   for x, b in zip(words, y, strict=True)) == score
        ds.append(d)
    print('Attained scores 0 through', max(table), 'with d', ds, flush=True)


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'native-room-transitions.txt'
    tables(path)
    check_words(path)
    shared, pages = catalogue(path)
    check_cpp(path, pages)
    attain(shared, pages, HIGH, HIGH_CASES)
    attain(shared, pages, MIXED, MIXED_CASES)
    ceilings(shared, pages)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
