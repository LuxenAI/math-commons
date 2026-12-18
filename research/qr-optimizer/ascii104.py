"""Replay the 104-bit endpoint filters and the 11-Q control. See ASCII104.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors, proofs
from emit import stream
from larger import TMP, tables
from mappings import CODECS
from optimize import HEADER, capacity, certify, solve
from projection import floor
from queue_words import catalogue

CASES = {'Q': 448, 'M': 549, 'L': 661}


def inventory(words):
    native = {(p, x, y): mask for (p, x, y), (mask, _, _, _) in words.items()
              if p in (29, 30)}
    starts = {(p, x.hex(), y.hex(), mask) for (p, x, y), mask in native.items()
              if len(y) > len(x) and y.startswith(x)}
    assert starts == {(29, 'a1', 'a1a6', 1 << 21)} | {
        (p, 'a1', y, 1 << page) for p in (29, 30)
        for y, page in (('a1ae', 9), ('a1b1', 15))}
    aligned = [mask for (p, x, y), mask in native.items() if x == y]
    assert aligned and all(mask & 1 << 29 and not mask & 1 << 20 for mask in aligned)

    # No unaligned excursion can return to zero in an omitted native prefix.
    ahead = {x[len(y):] for p, x, y in native if len(x) > len(y) and x.startswith(y)}
    assert ahead == {b'\x82'}
    assert all(y[0] >= 0xa1 and len(y) == 2 and len(x) <= 3 for p, x, y in native)
    seen, todo = set(), [b'']
    while todo:
        q = todo.pop()
        for p, x, y in native:
            if len(x+q) > 2 and (x+q).endswith(y):
                r = (x+q)[:-2]
                if r not in seen:
                    seen.add(r)
                    todo.append(r)
    assert seen == {b'\xd1', b'\xe4'}
    print('Native departures', len(starts), 'aligned spellings', len(aligned),
          'positive predecessors D1 E4')


def prices():
    assert HEADER[4][:2] == (12, 20)
    for mode in (1, 2):
        for count in range(1, 3):
            body = (10*count+2)//3 if mode == 1 else (11*count+1)//2
            assert 18 <= HEADER[mode][0]+body <= 20*count
            assert HEADER[mode][1]+body >= 8*count
    assert min(HEADER[1][0]+4, HEADER[2][0]+6) == 18
    for mode, discount in ((8, 9), (13, 5)):
        for count in range(1, 256):
            assert HEADER[mode][1]+13*count >= 20+(16-discount)*count
            assert HEADER[mode][0]+13*count <= 12+(16+1)*count
    print('Checked both neutral headers and 510 native segment lengths')


def control(words):
    parts = ((29, 'd6d0a1b1b1b1a1c0a1c0a1b1c0a1a1c0c0a1a1aec0c0a1b1a1aec0c0a1b1'),
             (4, 'b7aea1c0a7'), (30, 'a1a4'), (22, 'a1b1c088a7d088a7a3c2a021'))
    plan = tuple((p, 13 if p > 25 else 4, bytes.fromhex(w)) for p, w in parts)
    raw = b''.join(w for p, m, w in plan)
    text = ''.join(w.decode('euc_kr' if p == 30 else CODECS[p]) for p, m, w in plan)
    assert len(raw) == 49 and len(text) == 33 and text[-1] == '!'
    assert len(stream(5, plan)) == 448
    labels = [p for p, mode, w in plan for _ in range(len(w)//(2 if mode == 13 else 1))]
    ((guess, base),) = factors(text, raw, False)
    assert guess == 0 and len(base) == len(labels)
    strict = [x for x, _ in base]
    assert strict[0] == raw[:2] and strict[-1] == b'!'
    new = [w[i:i+size] for _, mode, w in plan for size in [2 if mode == 13 else 1]
           for i in range(0, len(w), size)]
    q = b''
    mask = joins = d = k = cells = count = hits = 0
    for i in range(1, len(strict)-1):
        x, y, p = strict[i], new[i], labels[i]
        mask1, cost, kanji, hit = words[p, x, y]
        common = mask & mask1
        joins += bool(common)
        mask = common or mask1
        d += cost
        k += kanji
        hits += hit
        cells += len(y) == 2
        count += len(y) == 1
        assert (q+y).startswith(x)
        q = (q+y)[len(x):]
        assert bool(q) == (i < len(strict)-2)
    assert (cells, count, joins, d, k, hits) == (15, 16, 4, 6, 0, 1)
    assert 8*49+32*(16+16-joins)-5*(16-d)-4*k == 1238 > capacity(10, 'Q')
    assert solve(text, raw, 0, False).bits == 1059
    assert [p['bits'] for p in proofs(text, raw, False)][:2] == [1059, 1242]
    assert floor(text, raw, 0) == 448 == next(proofs(text, raw, True))['bits']
    v, old, image = certify(text, raw, 'Q', False)
    w, new, compact = certify(text, raw, 'Q', True)
    assert (v, old.bits, w, new.bits) == (11, 1247, 5, 448)
    assert new.segments == plan
    folder = Path('out/ascii104')
    folder.mkdir(exist_ok=True, parents=True)
    (folder/'base.png').write_bytes(image)
    (folder/'expanded.png').write_bytes(compact)
    print('Row 441 contact has d=6, k=0 and four joins. New lower bound 1238')
    print('11-Q to 5-Q, 1059 / 1247 / 448, cuts 1059 / 1242 / 448, both readers')


PROBE = r"""
#include <cassert>
int yCap, narrow, middle;
#define QR_FULL76 yCap
#define QR_NARROW narrow
#define QR_MIDDLE middle
#define QR_ASCII104
#define QR_HKS32
#define main narrow_main
#include "narrow_l.cpp"
#undef main

int main() {
    Tight f(false);
    Tight::State s;
    s.headers=52; s.page=20; s.mode=8;
    int tests=0, numeric=0, skipped=0;
    while (cin>>yCap>>narrow>>middle) {
        f.precise=true; f.initialPage=29;
        for(int n=1;n<=(yCap-104)/13;n++) for(int a=0;a<=2;a++) {
            int rem=yCap-104-13*n-8*a;
            if(rem<=0 || rem%8) continue;
            int b=rem/8;
            f.lim={104,n,1,b,0,0,7,8,a,1};
            assert(f.byteASCII104(f.lim));
            bool bridge=n<=23 && b<=32 && (!a || b+a<=32);
            assert(bridge==f.excludesHKS32(s));
            numeric+=bridge;
            for(int d=1;d<=min(n,7);d++) for(int k=0;k<=n-d;k++)
            for(int u=0;u<=6;u++) {
                f.lim.u=u;
                int bytes=2*n+b+a, words=n+b+a;
                int lower=8*bytes+32*(n+b-u)-5*(n-d-k)-9*k;
                bool declared=8*bytes+12*words+n<narrow;
                assert((declared && lower>middle)==f.costly104(d,k));
                tests++;
            }
            f.lim.words++;
            assert(!f.byteASCII104(f.lim) && !f.costly104(6,0));
        }
        if(yCap==448) {
            for(int i=0;i<256;i++) {
                f.lim={104+12*!!(i&1),16,10,16,!!(i&2),4,6,7,1,1+!!(i&4)};
                f.reverse=i&8; f.precise=!(i&16);
                f.initialPage=i&32 ? 20 : (i&64 ? 30:29);
                s.marked=i&128;
                assert(f.excludesHKS32(s)==!(i&143));
                assert(f.costly104(6,1)==!(i&63));
                assert(!f.costly104(6,2));
                skipped++;
            }
            f.reverse=false; s.marked=false;
        }
    }
    cout<<tests<<" middle comparisons, "<<numeric<<" bridge guards, "
        <<skipped<<" scope tests"<<endl;
}
"""


def verify():
    prices()
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as tmp:
        folder = Path(tmp)
        binary, path = folder/'probe', folder/'rules'
        tables(path)
        words, _, _ = catalogue(path)
        inventory(words)
        control(words)
        run(['g++', '-std=c++20', '-O0', '-DQR_SHORT', '-DQR_WIDTH', '-DQR_ROUND',
             '-DQR_HIGH', '-I.', '-x', 'c++', '-', '-o', binary], input=PROBE,
            text=True, check=True)
        queries = ''.join(f'{y} {capacity(9, p)+1} {capacity(10, p)}\n'
                          for p, y in CASES.items())
        print(check_output([binary], input=queries, text=True), end='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
