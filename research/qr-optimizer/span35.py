"""Direct high-queue and two-page suffix checks. See SPAN35.md."""
from argparse import ArgumentParser
from array import array
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import check_output, run

from larger import TMP, tables
from mappings import CODECS, SHARED, units
from nojoin38 import DOT, word
from pair_l import PAGES, catalogue, checked_distances
from round_price import arcs
from third_price import entries

MAX_WORDS = 35
LETTERS = bytes.fromhex('a1a4a5a6a9aeb1b5b7bcbec0d0d3de')
HERE = Path(__file__).parent
INCLUDE = HERE/'span35.inc'


def shared_rules():
    rules = defaultdict(list)
    for c, y in SHARED.items():
        for x in set(units(c).values()):
            if min(x) < 128:
                continue
            r = word(c, x, y)
            rules[y].append(r)
            assert len(y) == 2 and min(y) >= 128
            if not r.d:
                assert len(x) <= 2
                if all(a in LETTERS for a in x):
                    assert all(b in LETTERS for b in y)
                if len(x) == 2 and x[0] in LETTERS and x[1] == y[0]:
                    assert y[1] in LETTERS
    return rules


def entrance(pages, p, d):
    # All emitted bytes from the dot through C are high. At five d,
    # the letters before the intact dot also have a known alphabet.
    def language(c, wrap):
        if c >= 128:
            for i, j in arcs(c, wrap):
                if d < 5 or i != 0 or j != 0 or c in LETTERS:
                    yield i, j

    rules = [r for r in pages[p] if min(r.x) >= 128]
    result = {}
    for wrap in (False, True):
        for q, bits in entries(rules, wrap, 8*MAX_WORDS, d, edges_for=language).items():
            assert bits % 8 == 0
            result[q] = min(result.get(q, inf), bits//8)
    assert len(result) == ({3: 131, 4: 24152, 5: 2004}[d] if p == 22 else 0)
    print('ECI', p, 'C spends', d, 'entrances', len(result), flush=True)
    return result


def prior_marks(rules, q, room):
    # Undo the S cells after the mark. An intact or split dot remains
    # at every such boundary, so there are always at least two bytes.
    if len(q) < 2 or DOT not in q and not q.startswith(DOT[1:]):
        return
    if q.endswith(DOT):
        yield q, room
    for r in rules.get(q[-2:], ()):
        if r.d <= room:
            yield from prior_marks(rules, r.x+q[:-2], room-r.d)


def predecessors(rules, q, room):
    if len(q) >= 2:
        for r in rules.get(q[-2:], ()):
            if r.d <= room:
                yield r.x+q[:-2], room-r.d
    else:
        # An S step ending with a one-byte queue used the first
        # byte of its own output. Include these overlaps explicitly.
        for y, options in rules.items():
            if y[1:] == q:
                for r in options:
                    if len(r.x) > 1 and r.x.endswith(y[:1]) and r.d <= room:
                        yield r.x[:-1], room-r.d


def generate(pages):
    rules = shared_rules()
    costs = {}
    for p, d in ((22, 3), (7, 4), (22, 4), (7, 5), (22, 5)):
        for q, m in entrance(pages, p, d).items():
            costs[q, d] = min(m, costs.get((q, d), inf))
    before, after = {}, {}
    for (q, d), m in sorted(costs.items(), key=lambda item: item[1]):
        for z, room in prior_marks(rules, q, 5-d):
            for spare in range(room+1):
                if not spare and any(c not in LETTERS for c in z):
                    continue
                after.setdefault((z, 5-spare), m)
                work = list(predecessors(rules, z, spare))
                while work:
                    t, left = work.pop()
                    key = t, 5-left
                    if key in before or not left and any(c not in LETTERS for c in t):
                        continue
                    before[key] = m
                    work.extend(predecessors(rules, t, left))

    data = ['R"span35('+LETTERS.hex()]
    for marked, costs in enumerate((before, after)):
        for limit in (4, 5):
            values = sorted((q, m) for (q, d), m in costs.items() if d == limit)
            assert len(values) == ((24984, 1819), (24232, 1508))[marked][limit-4]
            print('After' if marked else 'Before', 'd cap', limit, 'prices', len(values))
            for q, m in values:
                data.append(f'{limit} {marked} {q.hex()} {m}')
    return '\n'.join(data)+'\n)span35"\n'


PROBE = r"""
#define main interval_probe_control
#define QR_SPAN35
#include "narrow_l.cpp"
#undef main
int main() {
    if (span35::allows("invalid", 4, 35, false)==false ||
        span35::allows(unhex("a1"), 4, 35, true) ||
        span35::allows(unhex("a1"), 5, 35, true)) return 4;
    Tight ft(false);
    string x, y;
    int p, m, hit;
    Mask mask;
    while (cin>>x>>y>>p>>m>>mask>>hit) {
        if (p && p<=24) ft.add({unhex(x),unhex(y),mask,p,m==4,bool(hit)},m);
    }
    if (!cin.eof()) return 2;
    ft.buildMixed();
    for (auto& b:ft.mixed) {
        cout.write((char*)b.one.data(),b.one.size()*sizeof(int));
        cout.write((char*)b.pairDist.data(),b.pairDist.size()*sizeof(int));
    }
    return cout ? 0 : 3;
}
"""


def check_mixed(path):
    # Compute the final page prices independently in Python. Check the
    # C++ first-page prices as local inequalities for every live rule.
    rules = defaultdict(set)
    with path.open() as source:
        for line in source:
            a, b, p, mode, _, _ = line.split()
            p, x, y = int(p), bytes.fromhex(a), bytes.fromhex(b)
            if not p or mode != '4' or len(y) != 1:
                continue
            assert p in (*PAGES, 20) and y[0] >= 128
            if len(x) == 3 and x[1] == y[0]:
                assert min(x) >= 128
            if min(x) < 128:
                continue
            c = y.decode('shift_jis' if p == 20 else CODECS[p])
            fee = 128*word(c, x, y).d+1
            rules[p].add((x, y[0], fee))
            if len(x) == 3 and x[1] == y[0]:
                rules[p].add((x[:2], y[0], fee))
    assert set(rules) == {*PAGES, 20}

    exe = TMP/'span35-probe'
    run(['g++', '-std=c++20', '-O1', '-DQR_SHORT', '-DQR_HIGH', '-DQR_WIDTH',
         '-DQR_ROUND', '-I.', '-x', 'c++', '-', '-o', exe], input=PROBE.encode(), check=True)
    with path.open('rb') as source:
        data = array('i', check_output([exe], stdin=source))
    stride = 256+131072
    pages = sorted(set(rules)-{22})
    assert len(data) == stride*len(pages)
    for index, p in enumerate(pages):
        single, pair = checked_distances(rules[p])
        start = index*stride
        one = data[start:start+256]
        two = data[start+256:start+stride]
        assert min(one) >= 0 and min(two) >= 0
        assert all(x <= y for x, y in zip(one, single))
        for (i, j, wrap), price in pair.items():
            assert two[512*i+2*j+wrap] <= price
        for x, y, fee in rules[22]:
            assert all(one[i] <= fee+one[y] for i in x)
            for i, j in zip(x, x[1:]):
                assert two[512*i+2*j] <= fee+one[y]
            if len(x) > 1:
                assert two[512*x[-1]+2*x[0]+1] <= fee+one[y]
            for a in range(128, 256):
                assert two[512*x[-1]+2*a] <= fee+two[512*y+2*a+1]
                assert two[512*a+2*x[0]+1] <= fee+two[512*a+2*y]
    print('Checked mixed suffix prices from 22 to', len(pages),
          'other pages,', len(data), 'entries')


def verify(write):
    TMP.mkdir(exist_ok=True)
    path = TMP/'span35-words.txt'
    tables(path)
    _, pages = catalogue(path)
    text = generate(pages)
    if write:
        INCLUDE.write_text(text)
    assert INCLUDE.read_text() == text
    check_mixed(path)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate span35.inc')
    verify(parser.parse_args().write)
