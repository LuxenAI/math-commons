"""Private QR long envelope. Read ENVELOPE.md for outstanding hypotheses.

Use python3 -B envelope.py. No solvers or reader packages are required.
"""
from collections import defaultdict
from itertools import combinations_with_replacement

from mappings import (CYCLES, HANZI, PLAIN, SHARED, alphabet, pages, reduced_heights,
                      reversible, units)

BUDGET = 745
END = 23624

# Integral dual certificate, checked below against the installed mappings.
LATIN = bytes.fromhex(
    "0000000000000000000000000000000000000000000000000000000000000000"
    "0000000000000000000000000000000000000000000000000000000000000000"
    "0303020303020303020203020303030302020202020202030302030203030302"
    "0202030203020202020202030202030303030202030303020302030202030200"
    "0203020201020302030303020302020303030303020203030202020302030203"
    "0202030302030203030304030303030402030303030202010303040303030304"
    "0303020403030202020203020303020203040203020202020102020302020303"
    "0303020202030203030302030303020302030202030202020103030203050204"
)


def implicit_proof(old):
    def w(x):
        return sum(LATIN[b] for b in x)

    assert len(LATIN) == 256
    singles = cells = kana = 0
    for c, words in old.items():
        sj = reversible(c)
        lat = units(c).get(3)
        for x in words:
            if lat and x != lat:
                assert w(x) - w(lat) >= 2
                singles += 1
            for y in (sj, PLAIN.get(c)):
                if y and len(y) == 2:
                    assert w(x) - w(y) >= -3
                    cells += 1
            if sj and len(sj) == 1 and x != sj:
                assert len(x) >= 3
                kana += 1
    assert singles > 100 and cells > 45000 and kana == 63
    print('Latin-1 inequalities, CJK inequalities, kana alternatives', singles, cells, kana)

    maxima = [0, 0, 0]
    for B in range(1, BUDGET // 100 + 1):
        for h in range(1, BUDGET // 17 + 1):
            for t in range(BUDGET // 32 + 1):
                R = BUDGET - 90 - 100 * B - 17*h - 32*t
                if R < 0:
                    continue
                # n <= h + 2b + B + u. In the three implicit cases
                # b <= floor(3h/2), t, t + floor((h+t)/2) respectively.
                shared = 48*h + 8*t + 40*B + R//3
                if t == 0:
                    maxima[0] = max(maxima[0], shared + 80*(3*h//2))
                maxima[1] = max(maxima[1], shared + 80*t)
                maxima[2] = max(maxima[2], shared + 80*(t + (h+t)//2))
    assert max(maxima) < 9113
    print('Implicit upper bounds on X for Latin-1, UTF-8, Shift JIS', *maxima)


def potentials(tables, cycles):
    """Construct integer potentials by lowering invalid upper bounds."""
    leads = {x[0] for x in SHARED.values()}
    assert SHARED['·'] == bytes.fromhex('a1a4')
    weights = {}
    marked = {}
    for e, table in tables.items():
        z = cycles.get(e, ())
        edges = [(y, x) for y, words in table.items() for x in words if x != bytes([y])]
        marked[e] = {(y, x) for y, x in edges if len(x) == 1 and x[0] in z and y in z}
        ordinary = sorted(set(edges) - marked[e])
        height = 15 if e in (7, 22) else 8
        for hi in range(11):
            w = [height] * 256
            w[161] = min(hi, height)
            w[164] = min((5 if e == 7 else 10)-hi, height)
            if e == 7:
                w[0xa3], w[0xf5] = 7, 4
            if e == 22:
                w[0xb4] = 10
            while min(w) >= 0:
                previous = w.copy()
                for y, x in ordinary:
                    w[y] = min(w[y], sum(w[b] for b in x) + len(x) - 2)
                if previous == w:
                    break
            if min(w) >= 0:
                break
        assert 0 <= min(w) and max(w) <= height
        assert w[161] + w[164] <= 10 and all(w[b] <= 14 for b in leads)
        assert max(w[a]+w[b] for a, b in SHARED.values()) <= 23
        for y, x in ordinary:
            assert sum(1 + w[b] for b in x) - (1 + w[y]) >= 1
        weights[e] = w
    print('Singleton page potentials', len(weights), 'marked rules', sum(map(len, marked.values())))
    return weights, marked


def h_suffixes(old, rev):
    def transitions(cells):
        table = defaultdict(list)
        for c, y in cells.items():
            for x in old[c]:
                a, b = x[::rev], y[::rev]
                if b.startswith(a) and len(a) < len(b):
                    table[None].append((a, b, c))
                table[a[0]].append((a, b, c))
        return table

    H = transitions(HANZI)
    G = transitions(SHARED)

    def advance(row, table, dot_only=False):
        return {s[len(x):] for r in row for x, y, c in table[r[0] if r else None]
                if (not dot_only or c == '·') and (s := r+y).startswith(x) and len(s) > len(x)}

    # G alone cannot start a positive suffix that reaches dot.
    first = advance({b''}, G)
    assert not advance({b''}, G, True) and not advance(first, G)
    # K / ECI 20 cannot start such a suffix from equal lengths either.
    for c, words in old.items():
        if y := reversible(c):
            assert all(len(x) >= len(y) or not y[::rev].startswith(x[::rev]) for x in words)
    h, g, dot = {b''}, set(), set()
    # ECI 29 with a single non-ASCII Byte cell: permit insertion anywhere
    # in an H run, including its endpoints, before the terminal G run.
    V = transitions({c: y for c in old if (y := units(c).get(29)) and len(y) == 2})
    v, gv = advance(h, V), set()
    seeds = set()
    for i in range(1, 17):
        if i <= 8:
            assert not advance(v | gv, G, True)
            gv = advance(v | gv, G)
            v = advance(advance(h, H), V) | advance(v, H)
        dot = advance(dot, G) | advance(h | g, G, True)
        g = advance(h | g, G)
        h = advance(h, H)
        assert not dot or i >= 14
        assert all(len(q) <= i-8 and SHARED['·'][::rev] in q for q in dot)
        seeds.update(dot)
    return seeds


def check_h(old, tables, weights, marked):
    sizes = []
    for rev in (1, -1):
        seeds = h_suffixes(old, rev)
        sizes.append(len(seeds))
        for e, w in weights.items():
            assert all(sum(1 + w[b] for b in q) <= 108 for q in seeds)
            if e not in CYCLES or not seeds:
                continue
            # Include identity moves. Every marked path to empty is rejected.
            index = defaultdict(list)
            for y, words in tables[e].items():
                for x in words:
                    index[x[::rev][0]].append((x[::rev], bytes([y]), (y, x) in marked[e]))
            todo = [(q, False) for q in seeds]
            seen = set(todo)
            while todo:
                q, hit = todo.pop()
                for x, y, mark in index[q[0]]:
                    s = q+y
                    if s.startswith(x):
                        state = (s[len(x):], hit or mark)
                        if not state[0]:
                            assert not state[1]
                        elif state not in seen:
                            seen.add(state)
                            todo.append(state)
    assert sizes == [17, 0]
    print('Standalone H to G dotted residuals by direction', *sizes)


def implicit_reductions():
    # X <= 3F when the expanded spelling contains no byte segment.
    # If all expanded units can be copied then X <= 2Y.
    # The third case below is a = 0 (no changed singleton pair).
    ceilings = [3*BUDGET, 2*BUDGET//3,
                168*(BUDGET//17) + 40*(BUDGET//100) + BUDGET//3]
    assert max(ceilings) < 9113


def three(cut):
    tested = fits = 0
    for case, base in [('H', 460), ('HV', 560), ('V', 470)]:
        for h in range(1 if case == 'V' else 2, BUDGET//17 + 1):
            for t in ([0] if case == 'H' else range(1, 1 + (BUDGET-base)//32)):
                for j in range((BUDGET-base)//100 + 1):
                    R = BUDGET - base - 17*h - 32*t - 100*j
                    if R < 0:
                        continue
                    E = h+t
                    B = 1 + int(t > 0) + j
                    score = 99 if E <= 7 or (case == 'H' and h <= 15) else 108
                    if case == 'V' and t <= 7:
                        score = min(score, 109 - min(4, h))
                        if cut < 9113:
                            score = min(score, max(99, 108 - 7*(min(4, h)-1)))
                    if cut < 9113 and case == 'HV' and h == 8 and t == 1 and not j:
                        assert R < 32
                        continue  # no dot for any such H/V positive suffix
                    skip = 0
                    if case == 'V' and not j:
                        skip = max(1, 8-h) if score > 99 else 1
                    if t and R < 32 and not j:
                        skip = t+1
                    nbase = h + 2*(score+t+j) + B - skip
                    ceiling = 40*nbase + 8*E + (R//3 if R >= 32 else 0)
                    tested += 1
                    if ceiling < cut:
                        continue
                    assert R < 78  # no numeric or alphanumeric segment
                    for N in range((cut+15)//40, (END+15)//40+1):
                        x = max(cut, 40*N - 15)
                        if ceiling < x:
                            break
                        fits += 1
                        nmax = (8*N + 146 - base//5 - 20*j - 5*h - 8*t)//8
                        # For fixed n at least max(0,n-nbase) joins are forced.
                        # 40n-32 max(0,n-nbase) is increasing, so nmax suffices.
                        bound = 40*nmax + 8*E - 32*max(0, nmax-nbase)
                        assert bound < x, (x, case, h, t, j, R, bound)
    return tested, fits


def four():
    # Four explicit assignments, including S and G. N and A here denote
    # optional numeric and alphanumeric segments. B is an extra byte header.
    modes = [('', 0, 0), ('B', 0, 0), ('N1', 20, 1), ('A1', 21, 1),
             ('N2', 23, 2), ('A2', 26, 2), ('N3', 26, 3)]
    rows = []
    for pair in map(''.join, combinations_with_replacement('KHSV', 2)):
        for extra, Z, count in modes:
            J = 86 + sum(dict(H=18, K=14, S=20, V=20)[k] for k in pair)
            J += 20*(extra == 'B')
            A = min(8*count, Z+2)
            for h in range(1 + pair.count('K') + pair.count('H'), BUDGET//17 + 1):
                for t in range(BUDGET//32 + 1):
                    if 'H' not in pair and not ('V' in pair and t):
                        continue
                    if t and 'V' not in pair and extra != 'B':
                        continue
                    if 5*J + 17*h + 32*t + 5*Z - A > BUDGET:
                        continue
                    E = h+t
                    for d in range(-((8*E+A+15)//40), (146-J-5*h-8*t-Z)//8+1):
                        merges = (40*d+8*E+A+15)//32
                        rows.append((pair, extra, h, t, merges))
    assert len(rows) == 55 and max(h+t for _, _, h, t, _ in rows) == 7
    assert [r for r in rows if r[1]] == [('KH', 'N1', 3, 0, 0), ('KH', 'A1', 3, 0, 0)]
    # Two consumers, including the one-scalar ASCII special cases.
    cap = max(168*E + 80*92 + 120 + (BUDGET-590-17*E)//3
              for E in range((BUDGET-590)//17 + 1))
    assert cap == 8992
    tight = max(168*E + 80*92 + 120 + (BUDGET-590-17*E)//3 for E in range(8))
    assert tight == 8668
    # Single consumer V must pay at least one join.
    final = {}
    for pair, extra, h, t, merges in rows:
        if 'V' in pair and t and merges:
            key = (pair, h, t)
            final[key] = max(final.get(key, 0), merges)
    assert final == {('KV', 2, 1): 2, ('KV', 2, 2): 1, ('KV', 3, 1): 1,
                     ('HV', 2, 1): 1, ('VV', 2, 1): 1, ('SV', 2, 1): 1}
    caps = []
    for pair, h, t in final:
        E = h+t
        a = 30*E + 8 if pair in ('SV', 'VV') else 15*E
        caps.append(168*E + 80*a + 120 + BUDGET//3)
    assert max(caps) == 8712
    print('Four assignments, rows and terminal keys', len(rows), len(final))
    print('Conditional ceilings on X', cap, tight, max(caps))


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be active')
    old = dict(alphabet())
    implicit_proof(old)
    tables = pages(old)
    weights, marked = potentials(tables, reduced_heights(tables))
    check_h(old, tables, weights, marked)
    implicit_reductions()
    four()
    for cut in (9353, 9113, 8713):
        tested, fits = three(cut)
        widths = set()
        for x in range(cut, END+1):
            k = (x+55)//40
            N = k-1
            assert 40*N - 15 <= x <= 40*k - 16
            assert 5*(8*N+146) - x <= BUDGET
            widths.add(k)
        print('Conditional range', cut, END, 'thresholds', END-cut+1,
              'prices', len(widths), 'budget rows', tested, 'integer checks', fits)


if __name__ == '__main__':
    main()
