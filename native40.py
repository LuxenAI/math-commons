"""Maximum strict native eligibility through forty singleton words. See NATIVE40.md."""
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from larger import TMP, tables
from mappings import HANZI, SHARED, units
from native_room import HIGH, MIXED
from pair_l import DOT, catalogue
from round_price import arcs
from round_witness import finish

LIMIT = 40
# First word budget permitting each successive score, beginning at zero.
THRESHOLDS = (
    (9, 10, 11, 15, 19, 21, 24, 26, 29, 31, 33, 36, 39),
    (9, 10, 11, 13, 14, 17, 19, 22, 24, 26, 29, 30, 31, 33, 34, 37, 39, 40),
)


def search(exe, page, mixed, split):
    # Use each literal low byte, permitting a free rotation even for
    # a character outside the encoder's printable alphabet.
    low = list(range(128)) if mixed else []
    rules = sorted((x, y[0], d) for x, y, d in page if mixed or min(x) >= 128)
    rules.extend((bytes([c]), c, 0) for c in low)
    edges = [(c, i, j) for c in low+list(range(128, 256)) for i, j in arcs(c, split)]
    data = [(6 if split else 2, len(edges), len(rules)), *edges,
            *((len(x), y, d, *x) for x, y, d in rules)]
    text = ''.join(' '.join(map(str, row))+'\n' for row in data)
    out = check_output([exe], input=text, text=True)
    for line in out.splitlines():
        m, score, q, body = line.split()
        yield int(m), int(score), bytes.fromhex(q), bytes.fromhex(body)


def attain(q, body, m, score, mixed):
    # Construct a positive incoming queue for the dot. Then rotate
    # the suffix through S using exact identities and permitted ASCII.
    prefix, mark, suffix = q.rpartition(DOT)
    assert mark and (mixed or min(q) >= 128)
    r = b'\xb7' + suffix + prefix
    assert DOT == SHARED['·'] and b'\xb7' in units('·').values()
    r = (r + DOT)[1:]
    while suffix:
        w = suffix[:1] if suffix[0] < 128 else suffix[:2]
        if len(w) == 1:
            assert w[0] < 128 and chr(w[0]).isprintable()
        else:
            c = w.decode('euc_kr')
            assert SHARED[c] == w == HANZI[c]
        assert r.startswith(w)
        r = r[len(w):] + w
        suffix = suffix[len(w):]
    assert r == q
    assert sum(b >= 128 for b in body) == m
    strict = finish(q, body, len(q)-score)
    native = sum(len(x) == 2 and x in (units(c).get(20), HANZI.get(c))
                 for x, c in zip(strict, body.decode('cp1251'), strict=True))
    assert native == score
    return len(body)-m


def verify():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        exe, table = Path(folder)/'native40', Path(folder)/'table'
        run(['g++', '-O3', '-Wall', '-Wextra', '-std=c++20',
             Path(__file__).with_suffix('.cpp'), '-o', exe], check=True)
        tables(table)
        _, pages = catalogue(table)
        for mixed, earlier in enumerate((HIGH, MIXED)):
            best = [-1]*(LIMIT+1)
            witnesses = []
            for p in (7, 21, 22, 23):
                for split in (False, True):
                    for m, score, q, body in search(exe, pages[p], mixed, split):
                        assert 1 <= m <= LIMIT and score >= 0
                        for k in range(m, LIMIT+1):
                            best[k] = max(best[k], score)
                        if p == 22 and not split:
                            extra = attain(q, body, m, score, mixed)
                            assert score == len(witnesses)
                            witnesses.append(m)
                            if m > 25:
                                print('ECI 22', m, 'native', score, 'ASCII in C', extra,
                                      'entry', q.hex(), 'C', body.hex(), flush=True)
            assert tuple(witnesses) == THRESHOLDS[mixed]
            assert best == [sum(j <= m for j in witnesses)-1 for m in range(LIMIT+1)]
            assert best[9:26] == earlier
            assert all(best[m] <= m-9 for m in range(9, LIMIT+1))
            print('Mixed' if mixed else 'High', 'maxima', best[9:], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
