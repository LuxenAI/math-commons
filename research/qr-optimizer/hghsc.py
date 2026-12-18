"""A full 108-bit pattern with positive Byte excess. See HGHSC.md."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from expanded_prices import cases
from larger import TMP, tables
from mappings import HANZI, CODECS
from optimize import HEADER
from short_labels import check


def forced(row, price):
    j, h, h0, b, t, u, d, k, a, flag = row
    return (j == 108 and h0 > 1 and a <= 1 and not flag and t and d < 20 and b < 87
            and 108+13*h+8*(b+t+a) == price and b > 2*t+2*(d//2)+u+1)


def verify():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        catalogue = Path(folder)/'table'
        tables(catalogue)
        with redirect_stdout(StringIO()):
            shapes = check(catalogue, False)[108]
        assert len(shapes) == 11
        assert all('U' not in s and s.count('B') <= 1 for s in shapes)
        ends = {s for s in shapes if 'C' in s}
        assert ends == {'HGHSC', 'SHSC', 'HSHC', 'HSCH'}
        assert {s for s in ends if set(s) & set('BFGT')} == {'HGHSC'}
        print('108-bit forward layouts', len(shapes), 'with C', sorted(ends))

        # Every ordinary Hanzi word is available unchanged in Byte mode on 29.
        # The G-edge test can move a native pair to the adjacent H segment.
        for c, y in HANZI.items():
            assert c.encode(CODECS[29]) == y and len(y) == 2
        native, other = set(), set()
        for line in catalogue.read_text().splitlines():
            a, b, p, m, mask, dot = line.split()
            if (p, m) != ('29', '4'):
                continue
            y = bytes.fromhex(b)
            assert len(y) == 2 and min(y) >= 128
            if 0xa1 <= y[0] <= 0xa4 or 0xb0 <= y[0] <= 0xfa:
                assert HANZI[y.decode(CODECS[29])] == y
                native.add(y)
            else:
                assert y.decode(CODECS[29]) not in HANZI
                other.add(y)
        assert native == set(HANZI.values())
        print('ECI 29 pairs', len(native), 'native', len(other), 'other')
        assert HEADER[13][0] == 16 and HEADER[4][0] == 12
        assert 5*(16-13) < 16 <= 6*(16-13)

    # No 12-bit loss, and no one-character neutral segment, in this residue.
    ascii_prices = {0, 8, HEADER[1][0]+4, HEADER[2][0]+6}
    assert ascii_prices == {0, 8, 18, 19}
    assert all((x+12) % 8 for x in ascii_prices)
    assert {x for x in ascii_prices if x % 8 == 0} == {0, 8}
    with redirect_stdout(StringIO()):
        _, rows = cases('L', 664, tight=True)
    chosen = [i for i, row in enumerate(rows, 1) if forced(row, 664)]
    assert {192, 198, 199, 208, 209, 210} <= set(chosen)
    print('L664 full H G H S C rows', len(chosen), chosen)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
