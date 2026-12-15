"""Audit saved 660-L and 548-M coverage. Use expanded_prices.py to rerun traversal."""
from hashlib import sha256
from pathlib import Path

from expanded_prices import cases

CHECKS = (
    ('L', 660, 2322, 387, 6, (1014828636, 18266360),
     '37b7f372a26f76763dec797041c05b7c5cecefc213fdbd4c3d37911935eb2872',
     'fe9e50add6cb98b6aee188939f44df104f4b1285cb8cc1177eb228ef5be41468',
     '18fc3c96f8da05337ca2d0fcf42ef6c465a5a58a442483b983c057220a4e211e'),
    ('M', 548, 3142, 396, 12, (504427138, 144064222),
     'c35d05b201f436d6989cac275d54bf2c86d3b7e307bfb101babe610416a46559',
     '1ed3c3bc3c1c96774fb8f7b7e52ca93be4e1d1ec20c7afc14cecada0adff2b30',
     'a2f640d4a5530cd376d699b95162601079c71f7b4c578ef508562b705480a0a8'),
)


def digest(rows):
    return sha256(''.join(' '.join(map(str,r))+'\n' for r in rows).encode()).hexdigest()


def check(level, price, n, b, retries, totals, inputs, tests, archive):
    gb, patterns = cases(level,price,tight=True)
    assert (len(patterns),len(gb)) == (n,b)
    assert (digest(patterns),digest(gb)) == (inputs,tests)
    file = Path('out')/f'replay-{level}{price}.txt'
    print(level,price,'input lists match',n,'patterns and',b,'GB tests',flush=True)
    if not file.exists():
        raise FileNotFoundError(f'{file} requires the saved run in the checkpoint archive')
    assert sha256(file.read_bytes()).hexdigest() == archive
    lines = iter(file.read_text().splitlines())
    assert next(lines) == f'{level} {price}, {b} GB tests and {n} header patterns, tight'
    counts, extra = [0,0], 0
    for header, cells, _, words, t, *_ in patterns:
        for rev in (0,1):
            line = next(lines)
            if line.startswith('Rechecked'):
                assert line == f'Rechecked exact Byte counts {cells} {words} {t}'
                extra += 1
                line = next(lines)
            prefix = f'Headers {header} reverse {rev} visits '
            assert line.startswith(prefix) and line[len(prefix):].isdigit()
            counts[rev] += int(line[len(prefix):])
    assert tuple(counts) == totals and extra == retries
    for text in ('1804804 marked 11241','1348427 marked 9368'):
        assert next(lines) == f'Byte prefix visits {text} peak 3'
    for cells, *_ in gb:
        fields = next(lines).split()
        assert fields[::2][:3] == ['Cells','prefixes','marked']
        assert fields[1] == str(cells) and fields[6:8] == ['suffix','visits']
        assert len(fields) == 9 and all(fields[j].isdigit() for j in (3,5,8))
    assert list(lines) == ['All GB2312 cases excluded',f'Excluded {price} for {level}']
    print('Visits forward and reverse',*counts,'exact retries',extra,'saved coverage complete')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for row in CHECKS:
        check(*row)
