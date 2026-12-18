"""Exact length prices at a direct entry with d <= 3 and no ASCII."""
from collections import Counter, defaultdict
from pathlib import Path

from nojoin38 import DOT, distances, inventory

LIMIT = 47


def after_dot(q, shared):
    """All inverse zero-d S paths through a marked dot."""
    if DOT not in q and not q.startswith(b'\xa4'):
        return
    for rule in shared.get(q[-2:], ()):
        if rule.y == DOT:
            yield q, (rule,)
        # Also allow this to be a later occurrence of the dot.
        for base, path in after_dot(rule.x+q[:-2], shared):
            yield base, path+(rule,)


def search():
    shared, rules = inventory()
    allows = distances(rules)
    incoming = defaultdict(list)
    back = {}
    for step in rules:
        incoming[step.y[0]].append(step)
        if len(step.x) > 1 and step.x.endswith(step.y):
            back[step.x[:-1], step.d] = step, None
    assert len(back) == 3
    front = list(back)
    entries, marked, opt = {}, {}, {}
    for m in range(1, LIMIT+1):
        new = []
        for q, paid in front:
            if paid == 3:
                for r, path in after_dot(q, shared):
                    entries.setdefault(q, m)
                    marked.setdefault(r, m)
                    value = 8*m+13*len(path)
                    if len(q) not in opt or value < opt[len(q)][0]:
                        opt[len(q)] = value, q, path, m
            if m == LIMIT:
                continue
            for edge in incoming[q[-1]]:
                d = paid+edge.d
                if d > 3:
                    continue
                r = edge.x+q[:-1]
                if (r, d) not in back and allows(r, 3-d, LIMIT-m-1):
                    back[r, d] = edge, (q, paid)
                    new.append((r, d))
        if m in (15, 19, 24, 34, 35, 37, 40, 44, 46, 47):
            print('Through', m, 'entries', len(entries), 'after dot', len(marked),
                  'entry lengths', dict(sorted(Counter(map(len, entries)).items())), flush=True)
        front = new
    print('Inverse states', len(back))
    print('A4 counts in valid C entries', Counter(q.count(0xa4) for q in entries))
    assert len(back) == 664487
    assert len(entries) == 1781 and len(marked) == 2037
    assert all(q.count(0xa4) == 1 for q in entries)
    assert sorted(opt) == list(range(4, 11))
    for length, (value, q, path, m) in sorted(opt.items()):
        words = list(path)
        r = q
        for edge in path[::-1]:
            assert r.endswith(edge.y)
            r = edge.x+r[:-2]
        start = r
        key = (q, 3)
        while key is not None:
            edge, key = back[key]
            words.append(edge)
        assert len(words) == m+len(path)
        assert sum(step.d for step in words) == 3
        for i, step in enumerate(words):
            if i == len(path):
                assert r == q
            assert r and (r+step.y).startswith(step.x)
            r = (r+step.y)[len(step.x):]
        assert not r
        price = min(t for entry,t in entries.items() if len(entry)==length)
        assert m == price == (15, 19, 24, 34, 40, 44, 46)[length-4]
        assert len(path)==1 and value==8*m+13
        print('Length', length, 'minimum C', price, 'body', value, 'S',len(path), 'C', m,
              'entry', q.hex(), 'before dot', start.hex())
        print('Steps',' '.join(e.x.hex()+'-'+e.y.hex() for e in words))
    return entries, marked


def closure(marked):
    # Invert the marked dot then an arbitrary preceding run of S
    # with zero d. Inverse edges never increase the byte count.
    shared, _ = inventory()
    out = {}
    for q, cost in sorted(marked.items(), key=lambda row: row[1]):
        assert len(q)>=3 and q.endswith(DOT)
        todo = [b'\xb7'+q[:-2]]
        while todo:
            state = todo.pop()
            if state in out:
                continue
            assert len(state)>=2
            out[state] = cost
            for rule in shared.get(state[-2:], ()):
                todo.append(rule.x+state[:-2])
    return out


def table(marked):
    # Save the price before the dot and after its emission. Bound the
    # table to 37 words for use inside the general price traversal.
    short = {q: m for q, m in marked.items() if m <= 37}
    before = closure(short)
    assert len(before)==385 and len(short)==314
    print('Through 37, premark keys', len(before), 'postmark keys', len(short))
    body = []
    for key, costs in [('before',before), ('after', short)]:
        body.append('static const unordered_map<string, int> '+key+'={')
        for q, m in sorted(costs.items()):
            assert 0 not in q
            code = ''.join('\\x%02x'%b for b in q)
            body.append('    {"%s",%d},'%(code,m))
        body.append('};')
    return '\n'.join(body)+'\n'


def preceding(page, before):
    from mappings import ONE, units
    from nojoin38 import word
    index = defaultdict(set)
    for c, pages in ONE.items():
        if page in pages and not c.isascii():
            for x in set(units(c).values()):
                r = word(c, x, pages[page])
                if r.d == 0:
                    index[r.y].add(x)
    layers = defaultdict(set)
    for q, m in before.items():
        layers[m].add(q)
    best = {}
    for m in range(1, 38):
        for q in layers[m]:
            if q in best:
                continue
            best[q] = m
            if m < 37:
                for x in index[q[-1:]]:
                    layers[m+1].add(x+q[:-1])
    print('With a preceding group on', page, len(best), 'queues up to', max(map(len,best)))
    return len(best), max(map(len, best))


def verify():
    _, marked = search()
    assert table(marked) == Path('entry_span.inc').read_text()
    before = closure({q:m for q,m in marked.items() if m<=37})
    assert preceding(4, before) == (84018, 6)
    assert preceding(6, before) == (24157, 7)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
