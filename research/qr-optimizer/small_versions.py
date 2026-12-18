"""Sharp expanded bit and version floors for exact base versions 2..9.

Assume the narrow-width results in V1.md, BOUND224.md, BOUND272.md,
BOUND352.md and STAIRCASE.md. See SHORT_VERSIONS.md for the short-input
refinement and proof. Run in the configured private lab without -O.
"""
from functools import cache

from cases import cycle
from cuts import proofs
from dot_starter import POINTS as FIRST_DOTS, maximum_base
from frontier_l import BASE as L_BASE, POINTS as L_POINTS
from frontier_m import BASE as M_BASE, POINTS as M_POINTS
from midpoints import POINTS as MID_POINTS
from optimize import capacity, certify
from projection import floor
from staircase import step_upper


def copy_bounds(limit=224):
    """Upper bounds on X for expanded plans with copyable Hanzi of price <= t.

    Other than implicit Shift-JIS with some Byte segment, exact copying
    suffices. For the latter case, consider every possible segment length.
    S groups use assignment 20 and H groups use 29. A direct adjacent
    pair of Byte or single-Kanji segments can be packed as one Byte
    segment on page 20. Charge this saving on disjoint pairs only.
    """
    segments = []
    # Each mode costs >=3 bits per unit. Byte length counts raw bytes.
    for n in range(1, limit // 3 + 1):
        for kind, cost in (('N', 14 + (10*n+2)//3), ('A', 13 + (11*n+1)//2),
                           ('B', 12 + 8*n), ('K', 12 + 13*n), ('H', 16 + 13*n)):
            if cost <= limit:
                group = 'H' if kind == 'H' else 'S' if kind in 'BK' else ''
                eligible = kind if kind == 'B' or (kind == 'K' and n == 1) else ''
                segments.append((cost, group, eligible, kind == 'H' and n == 1))

    rows = [{} for _ in range(limit+1)]
    rows[0]['', '', False] = 0
    upper = list(range(limit+1))
    for p, states in enumerate(rows):
        for (last, pending, byte), gain in states.items():
            if byte:
                upper[p] = max(upper[p], p + gain)
            for cost, group, eligible, one_hanzi in segments:
                if p + cost > limit:
                    continue
                extra = 12 - int(one_hanzi) if group and group != last else 0
                tail = eligible
                if pending and eligible:
                    extra -= 12 - 3 * ((pending == 'K') + (eligible == 'K'))
                    tail = ''
                key = group or last, tail, byte or eligible == 'B'
                dest = rows[p + cost]
                dest[key] = max(dest.get(key, -limit), gain + extra)
        if p:
            upper[p] = max(upper[p-1], upper[p])
    return upper


@cache
def bounds():
    """If the minimum expanded price is <= t, the base price is <= U[t]."""
    upper = copy_bounds()
    for t in range(182, 225):
        upper[t] = max(upper[t], maximum_base(t))
    for stop, table in ((272, L_BASE), (352, M_BASE)):
        for t in range(len(upper), stop+1):
            upper.append(max(x for y, x in table.items() if y <= t))
    # The largest bit threshold needed below is 505.
    for t in range(353, 506):
        upper.append(step_upper(t)[0])
    assert all(a <= b for a, b in zip(upper, upper[1:]))
    return upper


# H marks GB2312. The other units use Shift-JIS.
SHORT = {
    57: ('大ｽｷ', 'HBB'),
    74: ('西行ｷ', 'KHB'),
    95: ('｢富士山｣', 'BHHHB'),
    111: ('｢山海｣篇', 'BHHBH'),
    123: ('東京｢山｣', 'KHBHB'),
    147: ('｢山･海｣篇', 'BHBHBH'),
    157: ('東京･大阪湾', 'KHBHKH'),
    193: ('｢山海･川原･空｣', 'BHHBHHBHB'),
}


@cache
def example(y):
    """Construct a shared exact payload and check independent fixed-input floors."""
    if y in SHORT:
        text, kinds = SHORT[y]
        raw = b''.join(c.encode('gb2312' if k == 'H' else 'shift_jis')
                       for c, k in zip(text, kinds, strict=True))
    elif y >= 369:
        n, remainder = divmod(y - 113, 8)
        assert remainder == 0
        text, raw = cycle(n)
    else:
        samples = FIRST_DOTS + L_POINTS + M_POINTS + MID_POINTS
        text, raw = next((t, bytes.fromhex(h)) for p, t, h in samples if p == y)
    x = bounds()[y]
    assert next(proofs(text, raw, False))['bits'] == x
    assert next(proofs(text, raw, True))['bits'] == floor(text, raw, 0) == y
    return text, raw


def row(level, base_version):
    """Return the optimum and the two verified PNGs for a table cell."""
    if not 2 <= base_version <= 9:
        raise ValueError('Base version must be 2 through 9')
    upper = bounds()
    previous = capacity(base_version - 1, level)
    current = capacity(base_version, level)
    y = next(t for t, u in enumerate(upper) if u > previous)
    x = upper[y]
    assert upper[y-1] <= previous < x <= current
    version = next(v for v in range(1, base_version+1) if y <= capacity(v, level))
    text, raw = example(y)
    old, plan, original = certify(text, raw, level, expanded=False)
    new, plan2, optimized = certify(text, raw, level, expanded=True)
    assert (old, plan.bits, new, plan2.bits) == (base_version, x, version, y)
    return x, y, version, original, optimized


def verify():
    best = (0, '', 0, 0)
    pairs, prices = set(), set()
    for b in range(2, 10):
        for level in 'LMQH':
            x, y, v, _, _ = row(level, b)
            pairs.add((level, b))
            prices.add(y)
            saving = 100 * (1 - ((17 + 4*v)/(17 + 4*b))**2)
            best = max(best, (saving, level, b, v))
            print(f'{b}-{level} -> {v}-{level}   {x:4} -> {y:3} bits   {saving:.2f}% area saved',
                  flush=True)
    assert len(pairs) == 32
    print('Verified 32 pairs and', len(prices), 'distinct payloads')
    print('Largest area saving %.2f%% at %s from v%d to v%d' % best)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
