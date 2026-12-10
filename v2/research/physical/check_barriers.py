"""Check each barrier by path and strict sublevel cut on the full spin cube.

This deliberately does not use the quotient, the optimal-path search, or the
target list of barriers.cpp. The seed census and geodesic DP require its replay.
"""
import csv
from fractions import Fraction
from pathlib import Path

# N: ground energy, (tier energy, orbits, smallest d, largest d) for levels 1 and 2.
# Kale and Basu, arXiv:2611.19301v1, Table 1.
TIERS = {
    20: (26, (34, 4, 6, 8), (38, 7, 5, 7)),
    22: (39, (47, 29, 4, 9), (55, 101, 2, 6)),
    24: (36, (44, 1, 8, 8), (48, 1, 9, 9)),
    26: (45, (53, 6, 6, 9), (61, 20, 4, 9)),
    28: (50, (58, 1, 10, 10), (62, 2, 11, 11)),
    30: (59, (67, 4, 10, 13), (75, 19, 4, 11)),
}


def require(ok, diagnostic):
    if not ok:
        raise ValueError(diagnostic)


def direct(x, n):
    spins = [1 - 2 * ((x >> i) & 1) for i in range(n)]
    return sum(sum(a * b for a, b in zip(spins, spins[k:])) ** 2
               for k in range(1, n))


def cut(x, n, start, peak):
    # Update every correlation after one flip from its two incident pairs.
    # Search all configurations reachable with energy STRICTLY below the peak.
    seen = {x}
    queue = [x]
    for y in queue:
        spins = [1 - 2 * ((y >> i) & 1) for i in range(n)]
        corr = [sum(a*b for a, b in zip(spins, spins[k:])) for k in range(n)]
        require(sum(c*c for c in corr[1:]) >= start, (x, y, 'lower state in cut'))
        for i in range(n):
            z = y ^ (1 << i)
            if z in seen:
                continue
            seen.add(z)
            e = 0
            for k in range(1, n):
                incident = (spins[i-k] if i >= k else 0) + (spins[i+k] if i+k < n else 0)
                e += (corr[k] - 2 * spins[i] * incident) ** 2
                if e >= peak:
                    break
            else:
                queue.append(z)
    return len(queue)


def verify(r):
    n, x, e, h = (r[k] for k in ('N', 'seed', 'E', 'peak'))
    require(0 <= x < 1 << n and direct(x, n) == e, (x, 'invalid seed'))
    require(all(direct(x ^ (1 << i), n) >= e for i in range(n)), (x, 'not a trap'))
    require(h > e and h - e == r['barrier'], (x, 'height'))
    y, high = x, e
    for flip in r['flips']:
        i = int(flip, 36)
        require(i < n, (x, 'flip out of range'))
        y ^= 1 << i
        high = max(high, direct(y, n))
    require(high == h and direct(y, n) < e, (x, 'invalid escape path'))
    require((r['geodesic_peak'] == h) == (len(r['flips']) == r['distance'])
            and r['geodesic_peak'] >= h and len(r['flips']) >= r['distance'],
            (x, 'inconsistent path lengths'))
    return cut(x, n, e, h)


def main():
    with Path(__file__).with_name('barriers.csv').open(encoding='ascii') as stream:
        rows = [{k: v if k == 'flips' else int(v) for k, v in r.items()}
                for r in csv.DictReader(stream)]
    require(len(rows) == 195, 'missing or additional rows')
    # Twice the all-state bound and count of orbits attaining it.
    expected = {20: (11, 4), 22: (12, 2), 24: (13, 1),
                26: (14, 5), 28: (16, 1), 30: (20, 1)}
    total = 0
    for n, t in TIERS.items():
        for tier in (1, 2):
            group = [r for r in rows if (r['N'], r['tier']) == (n, tier)]
            ds = [r['distance'] for r in group]
            e, count, lo, hi = t[tier]
            require(len({r['seed'] for r in group}) == len(group) == count and
                    all(r['E'] == e and r['ground'] == t[0] for r in group)
                    and (min(ds), max(ds)) == (lo, hi), (n, tier, 'Table 1'))
            cuts = [verify(r) for r in group]
            gaps = [r['geodesic_peak'] - r['peak'] for r in group]
            strict = sum(g > 0 for g in gaps)
            if tier == 1:
                ratios = [Fraction(2 * r['barrier'], e - t[0]) for r in group]
                require(e == t[0] + 8 and strict == count and
                        (max(ratios), ratios.count(max(ratios))) == expected[n],
                        (n, 'first-tier lower bound'))
            total += strict
            print(n, tier, count, strict, max(gaps), max(cuts), flush=True)
    require(total == 172, 'detour count')
    print('195 path/cut pairs passed. 172 reported strict geodesic gaps.')


if __name__ == '__main__':
    main()
