"""Check the four high-byte prefix tables used under QR_PRE30."""
from collections import defaultdict
from pathlib import Path
import re
from subprocess import check_output, run

from larger import TMP, tables
from mappings import CODECS
from nojoin38 import word
from pair_l import catalogue

ROOT = Path(__file__).parent
LIMIT = 30
SIZES = {4: 78852, 6: 236573, 7: 45053, 22: 47065}


def starts():
    # The two source tables are independently replayed in entry_span.py
    # and span35.py. Read the pre-dot portions without calling C++.
    block = (ROOT/'entry_span.inc').read_text().split('};')[0]
    rows = re.findall(r'\{"([^"]+)",(\d+)\}', block)
    assert len(rows) == 385
    for q, m in rows:
        v = bytes.fromhex(q.replace('\\x', ''))
        if int(m) <= LIMIT and min(v) >= 128:
            yield v, int(m), 3
    lines = (ROOT/'span35.inc').read_text().splitlines()
    selected = [line.split() for line in lines if line.startswith('4 0 ')]
    assert len(selected) == 24984
    for _, _, q, m in selected:
        if int(m) <= LIMIT:
            v = bytes.fromhex(q)
            assert min(v) >= 128
            yield v, int(m), 4


def closure(page, rules):
    incoming = defaultdict(set)
    for x, y, d in rules:
        if min(x) >= 128 and d <= 1:
            r = word(y.decode(CODECS[page]), x, y)
            assert r.d == d and len(y) == 1
            incoming[y].add(r)

    buckets = [set() for _ in range(LIMIT+1)]
    for q, m, d in starts():
        buckets[m].add((q, d, 0))
    costs = {}
    done = set()
    for m in range(1, LIMIT+1):
        for q, d, mask in buckets[m]:
            costs.setdefault(q, m)
            if m == LIMIT or (q, d, mask) in done:
                continue
            done.add((q, d, mask))
            for r in incoming[q[-1:]]:
                if r.d+d <= 4 and not r.v & mask:
                    buckets[m+1].add((r.x+q[:-1], r.d+d, r.v))
        buckets[m].clear()
    return costs


PROBE = r"""
#define main qr_pre30_program
#include "narrow_l.cpp"
#undef main
int main() {
    GBStart gb;
    string x, y;
    int p, m, dot;
    Mask v;
    while (cin>>x>>y>>p>>m>>v>>dot)
        if (p==4 || p==6 || p==7 || p==22)
            gb.add({unhex(x),unhex(y),v,p,m==4,bool(dot)});
    if (!cin.eof()) return 2;
    string hex="0123456789abcdef";
    for (int p:{4,6,7,22}) {
        for (auto& [q,m]:span35::earlier(gb.last[p])) {
            cout<<p<<' ';
            for (unsigned char a:q) cout<<hex[a/16]<<hex[a%16];
            cout<<' '<<m<<'\n';
        }
    }
    return cout ? 0:3;
}
"""


def verify():
    TMP.mkdir(exist_ok=True)
    path, exe = TMP/'pre30-words.txt', TMP/'pre30-probe'
    tables(path)
    _, pages = catalogue(path)
    run(['g++', '-std=c++20', '-O1', '-DQR_SHORT', '-DQR_HIGH', '-DQR_WIDTH',
         '-DQR_ROUND', '-DQR_SPAN37', '-DQR_SPAN35', '-DQR_PRE30',
         '-I.', '-x', 'c++', '-', '-o', exe], input=PROBE.encode(), check=True)
    with path.open('rb') as source:
        rows = check_output([exe], stdin=source)
    assert rows.count(b'\n') == sum(SIZES.values())
    for p, n in SIZES.items():
        cpp = {bytes.fromhex(q.decode()): int(m) for row in rows.splitlines()
               for pg, q, m in [row.split()] if int(pg) == p}
        prices = closure(p, pages[p])
        assert len(prices) == n and cpp == prices
        print('ECI', p, n, 'queue prices agree, maximum length', max(map(len, prices)),
              flush=True)
    print('Checked all', sum(SIZES.values()), 'entries')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
