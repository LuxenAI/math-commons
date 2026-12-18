"""Check a reverse 88-bit opening with no base joins. See TERMINAL83.md."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from larger import tables
from mappings import decode1
from nojoin38 import Word, distances
from pair_l import catalogue, DOT, reverse_seed

LIMIT = 70
UTF = 1 << 26
START = b'\x83', UTF, 1


def index(path):
    shared, pages = catalogue(path)
    assert reverse_seed(shared) == (0xa4, 0xa1, False)
    rules = defaultdict(lambda: defaultdict(list))
    latin = set()
    for line in path.read_text().splitlines():
        old, new, a, mode, v, hit = map(str, line.split())
        p = int(a)
        if p not in (0, 7, 21, 22, 23, 26, 30):
            continue
        x, y = bytes.fromhex(old), bytes.fromhex(new)
        if p == 0:
            assert y != b'\x83'
            if y in x[:-1]:
                latin.add((x, y, int(v)))
            continue
        assert min(y) >= 128 and (mode == '13') == (p == 30)
        if min(x) < 128:
            continue
        mask = int(v)
        native = len(x) == 2 and (mask & (1 << 20) or
                                 mask & (1 << 29) and (161 <= x[0] <= 164 or 176 <= x[0] <= 250))
        d = len(x)-1-int(bool(native))
        if p in pages:
            assert (x, y, d) in pages[p]
        if p == 30:
            assert (x, y, d) in shared
        rules[p][y].append(Word(x, y, mask, d))
    assert latin == {(b'\xc3\x83', b'\xc3', UTF)}
    return rules


def contacts(table, limit, joins=0, budget=4):
    # In physical order the base leads, starting with 83. The two
    # marked bytes must be produced in order A1 A4 somewhere in q.
    inv = [Word(x[::-1], y, mask, d) for row in table.values() for x, y, mask, d in row]
    possible = distances(inv, reverse=True)
    seen = {(*START, 0)}
    layer = list(seen)
    for n in range(1, limit+1):
        new = []
        for q, mask, d, used in layer:
            for x, _, v, extra in table.get(q[:1], ()):
                common = mask & v
                saved = used+bool(common)
                if saved > joins or d+extra > budget:
                    continue
                r = q[1:]+x
                state = r, common or v, d+extra, saved
                if state in seen or not possible(r[::-1], budget-d-extra, limit-n):
                    continue
                seen.add(state)
                new.append(state)
                if DOT in r:
                    yield state
        layer = new
        if not layer:
            break
    print('C states including start', len(seen), flush=True)


def finish(entries, rules, joins=0, budget=4):
    # Try every positive number of shared words, and any positive
    # number of Byte words. The state includes the assignment mask
    # of the open strict run, the joins used, and the dot phase.
    shared, utf = rules[30], rules[26]
    partial = defaultdict(list)
    for y, row in utf.items():
        for i in range(1, len(y)):
            partial[y[:i]].extend(row)
    work = []
    known = set()
    counts = [0]*3

    def push(q, mask, d, phase, used):
        state = q, mask, d, phase, used
        if state in known:
            return
        known.add(state)
        counts[phase] += 1
        work.append(state)

    for q, mask, d, used in entries:
        assert DOT in q and 1 <= d <= budget
        push(q, mask, d, 0, used)

    while work:
        q, mask, d, phase, used = work.pop()
        if phase == 1:
            push(q, mask, d, 2, used)
        if phase == 2:
            rows = [utf.get(q[:j], ()) for j in (2, 3) if len(q) >= j]
            rows.append(partial.get(q, ()))
            # A missing scalar must use an identical UTF-8 word.
            # Its lead byte cannot occur again inside the word,
            # so a full copy must be present before this step.
            saved = used+bool(mask & UTF)
            if saved <= joins:
                for size in range(2, min(4, len(q), budget-d+1)+1):
                    if decode1(q[:size], 'utf8'):
                        push(q[size:]+q[:size], UTF, d+size-1, 2, saved)
        elif len(q) == 1:
            rows = [row for y, row in shared.items() if y.startswith(q)]
        else:
            rows = [shared.get(q[:2], ())]
        for row in rows:
            for x, y, v, extra in row:
                common = v & mask
                saved = used+bool(common)
                if saved > joins or d+extra > budget:
                    continue
                z = q+x
                if len(z) <= len(y):
                    if phase == 2 and y.startswith(z):
                        return counts, (q.hex(), x.hex(), y.hex())
                elif z.startswith(y):
                    r = z[len(y):]
                    after = phase or int(y == DOT)
                    if after or DOT in r:
                        push(r, common or v, d+extra, after, saved)
    return counts, None


def verify():
    with TemporaryDirectory() as folder:
        path = Path(folder)/'words.txt'
        tables(path)
        rules = index(path)
    # This incoming queue permits S and five F words with no additional d.
    q = bytes.fromhex('a1a4e781b8e5')
    _, contact = finish([(q, 0, 4, 0)], rules)
    assert contact
    print('Positive S and F control', q.hex(), contact, flush=True)
    for page in (7, 21, 22, 23):
        print('Page', page, 'C cap', LIMIT, flush=True)
        counts, contact = finish(contacts(rules[page], LIMIT), rules)
        print('Before mark, after mark, in UTF-8', *counts, 'terminal', contact, flush=True)
        assert contact is None
    print('At least', LIMIT+1, 'C words and', 88+13+8*(LIMIT+4), 'bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
