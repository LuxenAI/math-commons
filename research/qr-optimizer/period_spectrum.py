"""All strict savings X-Y at expanded prices P+11 and P+16."""
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from cuts import factors
from kanji_cut import segments
from mappings import CODECS, SINGLE, decode1
from optimize import band_of, capacity, certify, solve
from period import price
from period_strict import contacts, parse, rule, score
from period_tier import OPEN


def spectrum(t, b, delta):
    if b not in range(3) or t < 1 or delta not in (11, 16):
        raise ValueError
    if delta == 11:
        if t < (4 if b else 2):
            return set()
        if not b:
            result = {23}
            if t == 4:
                result.add(116)
            if t >= 5:
                result.add(140)
                if t%3 == 2:
                    result.add(47)
        else:
            if t == 4:
                return {156}
            result = {188}
            if t%3 != 1:
                result.add(7-2*b)
        if t >= 8 and t%3 == 2:
            result.add(220 if b else 164)
        return result
    if not b:
        if t == 1:
            return {2, 50, 74, 98}
        if t == 2:
            return {2, 26, 50, 74, 98, 119, 122}
        return {26, 74, 98, 122} | ({50, 143, 146} if t%3 == 2 else set())
    d = 74-2*b
    if t == 1:
        return {d, d+32, d+64}
    result = {d+32, d+64, d+96}
    if t == 2:
        result.add(152+2*b)
    elif t%3 == 2:
        result.update((184+2*b, d+128))
    return result


def recover(line):
    s, raw = '', b''
    for label in line.split()[3:-1]:
        a, m, _, y, _ = rule(label)
        codec = CODECS[a] if m == 4 else 'euc_kr' if a == 30 else 'gb2312'
        s += decode1(y, codec)
        raw += y
    return s, raw


@cache
def cores(b):
    rows = defaultdict(list)
    counts = Counter()
    reverse = False
    for line in contacts(b, 677 if b else 629).read_text().splitlines():
        if line.startswith('result 1 '):
            reverse = True
        if not line.startswith('path ') or int(line.split()[1].split('+')[1]) > 54:
            continue
        assert not reverse
        row, k, y, a, m, tail = parse(line, b)
        delta = y-price(k, b)
        assert 1 <= k <= 5 and m == 4 and delta in {0, 3, 8, 11, 16}
        if tail:
            assert a == 13
            counts['crossing'] += 1
            continue
        assert row[-1][1] == {(26, 4)}
        text, raw = recover(line)
        assert raw == b''.join(x for x, _ in row)
        if a == 29:
            assert not b and k in (2, 3) and delta >= 11
            assert 3*y-32*k+16 > score(k+1, b)+54
            if k == 3:
                assert raw.endswith(bytes.fromhex('e8e4baa5'))
                other = solve(text, raw, b)
                assert other.bits == y-2 and other.segments[0][0:2] == (26, 4)
                assert other.segments[-1] == (29, 13, bytes.fromhex('e8e4baa5'))
                counts['dominated'] += 1
                continue
        else:
            assert a in SINGLE
        x = segments(row, b)
        rows[k, delta, x-y].append((text, raw))
        counts['aligned', delta] += 1
    print('Band', b, 'core counts', dict(counts), flush=True)
    assert counts['dominated'] == (0 if b else 4)
    return rows


def possibilities(b, t, delta):
    # Prefix counts n2 and n3 pay 16 and 8 points respectively.
    # At most 48 + 16 points remain. n4 is fixed by t.
    answers = set()
    for k, d, gap in cores(b):
        if d > delta or (delta-d)%8:
            continue
        for n2 in range(5):
            for n3 in range(9-2*n2):
                n4, r = divmod(t-k-n2-2*n3, 3)
                if r or n4 < 0:
                    continue
                s = ((price(t, b)+delta-price(k, b)-d)//8 - 2*n2-3*n3-4*n4)
                if not 0 <= s <= (delta-d)//8:
                    continue
                for high in range(1+int(s > 0)):
                    diff = gap+OPEN[b]*(int(t > k)+high)
                    if diff >= 0:
                        answers.add(diff)
    return answers


def witness(t, b, delta, diff):
    assert diff in spectrum(t, b, delta)
    for (k, d, gap), examples in cores(b).items():
        if k > t or d != delta or diff != gap+OPEN[b]*(t > k):
            continue
        q, r = divmod(t-k, 3)
        prefix = '😀'*q+('', '߿', '☃')[r]
        if price(k, b)+8*len(prefix.encode()) != price(t, b):
            continue
        for text, raw in examples:
            s, data = prefix+text, prefix.encode()+raw
            plan = solve(s, data, b)
            if plan.bits != price(t, b)+delta:
                continue
            if plan.segments[1][0:2] != (30, 13):
                continue
            if sum(len(z)-len(z.decode(CODECS[a])) for a, m, z in plan.segments if m == 4) != t:
                continue
            assert solve(s, data, b, False).bits == plan.bits+diff
            return s, data
    raise AssertionError((t, b, delta, diff))


def verify():
    total = 0
    for b in range(3):
        for delta in (11, 16):
            for t in range(1, 25):
                values = possibilities(b, t, delta)
                assert values == spectrum(t, b, delta), (t, b, delta, values)
                if values:
                    assert max(values) <= (220 if b else 164)
                if t > 21:
                    assert values == spectrum(t+3, b, delta)
                if t <= 10:
                    print('Band', b, 'delta', delta, 't', t, sorted(values))
                for diff in sorted(values):
                    text, raw = witness(t, b, delta, diff)
                    for flag in (False, True):
                        rows = list(factors(text, raw, flag))
                        assert rows and all(not g for g, _ in rows)
                        target = price(t, b)+delta+(0 if flag else diff)
                        assert min(segments(row, b) for _, row in rows) == target
                    total += 1
    assert total == 433
    print('All attainable prices witnessed through t=24', total, flush=True)


def samples():
    out = Path('out/period-spectrum')
    out.mkdir(exist_ok=True, parents=True)
    cases = ((0, 16, 1, 'H', 5, 3), (0, 16, 5, 'Q', 5, 3),
             (0, 11, 7, 'Q', 5, 3), (1, 11, 95, 'Q', 12, 10),
             (1, 11, 71, 'H', 12, 10), (1, 16, 71, 'H', 12, 10),
             (2, 11, 1061, 'L', 28, 27), (2, 16, 584, 'Q', 28, 27))
    for b, delta, t, level, strict_v, expanded_v in cases:
        diff = max(spectrum(t, b, delta))
        text, raw = witness(t, b, delta, diff)
        y = price(t, b)+delta
        for flag, v, tag in ((False, strict_v, 'strict'), (True, expanded_v, 'expanded')):
            w, plan, png = certify(text, raw, level, flag)
            assert w == v and band_of(w) == b and plan.bits == y+diff*(not flag)
            assert plan.bits <= capacity(v, level)
            (out/f'{delta}-{t}-{level}-{tag}.png').write_bytes(png)
        print('Delta', delta, 't', t, level, y+diff, 'to', y, 'bits, versions', strict_v,
              'to', expanded_v, 'both readers', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    samples()
