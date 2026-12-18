"""A stronger joint exclusion for H K S C. See HKS24.md."""
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from hks32 import edges, entrances, native, reverse, tail_controls
from larger import TMP, tables
from pair_l import DOT, catalogue

CELLS, WORDS, EXCESS = 24, 32, 8


def compile_check(folder, source):
    path = Path(__file__).with_name(source + '.cpp')
    exe = folder / source
    run(['g++', '-O3', '-std=c++20', '-Wall', '-Wextra', path, '-o', exe], check=True)
    return exe


def marked_queues(exe, starts, pages):
    lines = [str(len(starts)), *(q.hex() for q in sorted(starts))]
    for p, rules in enumerate(pages):
        for y, row in sorted(rules.items()):
            for x, _, d in sorted(row):
                lines.append(f'{p} {x.hex()} {y.hex()} {d} {int(p==2 and y==DOT)}')
    log = check_output([exe], input='\n'.join(lines)+'\n', text=True).splitlines()
    assert log.pop() == '0 122025 2824437 484'
    assert len(log) == 10809
    print('H 122025 K 2824437 S 484 states, 10809 first-dot hits through three d')
    levels = [set() for _ in range(CELLS+1)]
    for line in log:
        n, d, word = line.split()
        q = bytes.fromhex(word)
        assert 1 <= int(n) <= CELLS and 2 <= int(d) <= 3 and q.endswith(DOT)
        levels[int(n)].add((q, int(d)))

    # Spend at least three d on C. Continue S through any repeated dots.
    s_rules = [rule for group in pages[2].values() for rule in group]
    seen = set()
    for n, layer in enumerate(levels):
        for q, d in layer - seen:
            seen.add((q, d))
            if n == CELLS:
                continue
            for x, y, fee in s_rules:
                if d+fee <= EXCESS-3 and (q+y).startswith(x) and len(q+y) > len(x):
                    levels[n+1].add(((q+y)[len(x):], d+fee))
    counts = Counter(d for q, d in seen)
    assert counts == {2: 1257, 3: 12671, 4: 590}
    print('S closure', len(seen), 'entries by d', sorted(counts.items()))
    return seen


def tail(exe, rules, words, d):
    graph, k = edges(words)
    transitions = [(c, i, j) for c, row in graph.items() for i, j in row]
    moves = [(len(x), y[0], fee, *x) for x, y, fee in rules]
    # No low byte below 64 starts in a candidate queue, nor can a
    # non-ASCII C emission introduce another low byte.
    assert all(min(q) >= 64 for q in words)
    assert all(min(x) >= 64 and y[0] >= 128 for x, y, fee in rules)
    moves.extend((1, c, 0, c) for c in range(64, 128))
    header = (k, WORDS, d, len(transitions), len(moves))
    data = ''.join(' '.join(map(str, row))+'\n' for row in [header, *transitions, *moves])
    return int(check_output([exe], input=data, text=True))


def verify(folder):
    path = folder / 'rules'
    tables(path)
    starts, native_rules = native(path)
    shared, pages = catalogue(path)
    assert set(shared) == {r for row in native_rules[2].values() for r in row}
    tail_controls(shared, pages)
    exe = compile_check(folder, 'hks24tail')
    for word, d, want in [('8ba7a1a4', 3, 15), ('7da7a1a4', 3, 15),
                          ('a7a7a1a4', 4, 10), ('a7a1a4a1b1', 5, 9)]:
        assert tail(exe, pages[22], {bytes.fromhex(word)}, d) == want
    print('Four exact word-count controls also passed')
    groups = defaultdict(set)
    forward = compile_check(folder, 'hks24forward')
    for q, d in marked_queues(forward, starts, native_rules):
        groups[d, len(q)].add(q)
    for (d, n), words in sorted(groups.items()):
        for p in (7, 22):
            assert tail(exe, pages[p], words, EXCESS-d) == WORDS+1
        print('Native d', d, 'length', n, 'queues', len(words), 'no C tail through 32')
    assert len(groups) == 19
    reverse(starts, native_rules, entrances(pages), cells=CELLS, excess=EXCESS,
            states_ks=61544, states_h=368034)
    print('H K S C requires 25 native cells, 33 C words including ASCII, or nine d')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        verify(Path(folder))
