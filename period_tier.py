"""Strict prices one byte above the sharp incompatible minimum. See PERIOD_TIER.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors
from kanji_cut import segments
from larger import tables
from mappings import CODECS, alphabet
from optimize import capacity, certify, solve
from period import example, implicit, price
from period_fit import second
from projection import floor

OUT = Path('out/period-tier')
BASE = (50, 72, 70)
OPEN = (24, 32, 32)
CORES = [(k, page) for k in (1, 2) for page in (0, 15, 22)]+[(3, 0)]


def path(k, page):
    words = ['26.4=d8/d8b7']
    if k > 1:
        words += ['26.4=b7/c2b7']+['26.4=c2b7/c2b7']*(k-2)
    words += ['30.13='+('b7' if k == 1 else 'c2b7')+'/a1a4',
              '30.13=a1/a1b1', '22.4=a4/a4', '22.4=a1b1/a7', '22.4=a4/a4', '22.4=a7a4/c3']
    if page:
        words.append(str(page)+'.4=c3/c3')
    words.append('15.4=c3b8/b8')
    return f'path {k%3}+{24*int(k == 3 or page != 0)} 0 ' + ' '.join(words) + ' 0'


def check_search(b, lines):
    cap = (554, 632, 638)[b]
    for rev, line in enumerate((lines[0], lines[-1])):
        name, r, top, left, right, *result = line.split()
        assert (name, int(r), int(top)) == ('result', rev, cap)
        values = list(map(int, result))
        assert all(v >= 3*price(t, b)-32*t for t, v in zip((3, 1, 2), values, strict=True))
        if rev:
            assert values == [cap+1]*3
        print('Band', b, line)
    assert lines[-2] == ('calls 2138' if not b else 'calls 1100')
    aligned, skipped = [], []
    for line in lines[1:-2]:
        if line in [path(*core) for core in CORES]:
            aligned.append(line)
        else:
            assert not b
            skipped.append(line)
    assert sorted(aligned) == sorted(path(*core) for core in CORES)
    if not b:
        # Verify every old +3-bit path including the single aligned exception.
        from period_gap import check_paths
        check_paths(0, skipped+[path(1, 0), path(2, 0)], lines[-2])
    print('Classified', len(aligned), 'plus', len(skipped), 'previous exceptions,', lines[-2], flush=True)


def search():
    implicit(dict(alphabet()), 638)
    with TemporaryDirectory() as tmp:
        exe, rules = Path(tmp)/'period', Path(tmp)/'rules'
        tables(rules)
        run(['g++', '-O3', '-std=c++20', '-D_GLIBCXX_ASSERTIONS',
             'period.cpp', '-o', exe], check=True)
        for b, cap in enumerate((554, 632, 638)):
            with rules.open() as f:
                lines = check_output([exe, str(b), str(cap), '--tier', '8'], stdin=f, text=True)
            check_search(b, lines.splitlines())


def core(k, page):
    text, data = example(1)
    text = text.replace('ط', 'ط'+'·'*(k-1))
    data = data[:2]+b'\xc2\xb7'*(k-1)+data[2:]
    if page:
        text = text[:-1]+b'\xc3'.decode(CODECS[page])+text[-1]
        data = data[:-1]+b'\xc3'+data[-1:]
    return text, data


def prices(t):
    return set(range(int(t > 1), 2+int(t > 1)+int(t >= 5 and t % 3 == 2)))


def formulas():
    for k, page in CORES:
        text, data = core(k, page)
        for flag in (False, True):
            rows = list(factors(text, data, flag))
            assert len(rows) == 1+flag and not any(g for g, _ in rows)
            for b in range(3):
                y = price(k, b)+8*int(k == 3 or page != 0)
                x = y+BASE[b]+OPEN[b]*((k > 1)+bool(page))
                assert min(segments(chain, b) for _, chain in rows) == (y if flag else x)
                assert solve(text, data, b, flag).bits == (y if flag else x)
        print('Core', text, data.hex(), 'strict minus expanded', *[
            BASE[b]+OPEN[b]*((k > 1)+bool(page)) for b in range(3)])
    # A singleton is either absent, neutral in Byte, or a high final byte.
    # Score <= 16+24 implies 2*n2+n3 <= 5. A 4-byte word is free in score.
    for t in range(1, 20):
        choices = set()
        for k, page in CORES:
            for n2 in range(3):
                for n3 in range(6-2*n2):
                    n4, rem = divmod(t-k-n2-2*n3, 3)
                    if rem or n4 < 0:
                        continue
                    for singleton in (0, 1, 2):
                        y = price(k, 0)+8*(int(k == 3 or page != 0)+2*n2+3*n3+4*n4+bool(singleton))
                        if y == price(t, 0)+8:
                            choices.add((k > 1)+bool(page)+(n2+n3+n4 > 0)+(singleton == 2))
        assert choices == prices(t), (t, choices)
    print('Exterior arithmetic checked through t = 19, then repeats every three', flush=True)


def witness(t, index, page=15):
    assert index in prices(t)
    if index == int(t > 1):
        text, raw = example(t)
        return text+'a', raw+b'a'
    text, raw = (second if index == 3 else example)(t)
    return text[:-1]+b'\xc3'.decode(CODECS[page])+text[-1], raw[:-1]+b'\xc3'+raw[-1:]


def verify():
    formulas()
    OUT.mkdir(exist_ok=True, parents=True)
    for t in range(1, 16):
        for index in sorted(prices(t)):
            text, raw = witness(t, index)
            for b in range(3):
                y = price(t, b)+8
                assert solve(text, raw, b).bits == y
                assert solve(text, raw, b, False).bits == y+BASE[b]+index*OPEN[b]
    print('All intermediate prices attained through t = 15 at all three widths')
    for t, level, x, y in ((2, 'H', 304, 206), (8, 'Q', 392, 270)):
        for page in (15, 22):
            text, raw = witness(t, max(prices(t)), page)
            assert floor(text, raw, 0) == y
            for flag, tag in ((False, 'base'), (True, 'expanded')):
                v, plan, png = certify(text, raw, level, flag)
                assert (v, plan.bits) == ((3, y) if flag else (5, x))
                (OUT/f'{level}-{page}-{tag}.png').write_bytes(png)
            print(level, page, text, raw.hex(), 'base', x, 'expanded', y,
                  '5 to 3, both readers and projection', flush=True)
    for b, v in enumerate((9, 26, 40)):
        for level in 'LMQH':
            cap = capacity(v, level)
            t = next(i for i in range(1, cap) if price(i, b)+9 > cap)-1
            assert price(t+1, b)+BASE[b]+OPEN[b] > cap
            print('If both fit, t <=', t, 'at', v, level, 'next P', price(t+1, b), 'cap', cap)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    verify()
