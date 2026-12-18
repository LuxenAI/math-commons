"""The first expanded price at t=5 or 6 above 7-L capacity. PERIOD_56.md."""
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cases import cycle
from cuts import proofs
from larger import TMP, tables
from mappings import CODECS
from optimize import capacity, certify
from period_q import parse
from period_q_tails import pairs
from projection import floor

HERE = Path(__file__).resolve().parent
OUT = HERE/'out'/'period-56'


def example(t):
    if t == 5:
        text,raw = cycle(37)
        assert text.startswith('ط·') and raw.startswith('ط'.encode())
        return '😀ط·'+text[1:], '😀ط·'.encode()+raw[2:]
    assert t == 6
    text = '”Б坎Пē妤šĄęĄšˇźĄąˇĽ§·ЅА€ЅР€НЈЭЈнЈэЈ§ЈВ\xa0№'
    raw = bytes.fromhex('a1b1a7a2bfb2a7b1a8a5e6a5b9a1eaa1b9b7bca1b1b7a5a7'
                        'a1a4bdc088bdd088cda3dda3eda3fda3a7a3c2a0b9')
    return text,raw


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    for t in (5,6):
        text,raw = example(t)
        for expanded,version,bits in ((False,8,1272),(True,4,457)):
            v,plan,png = certify(text,raw,'L',expanded)
            assert (v,plan.bits) == (version,bits)
            assert next(proofs(text,raw,expanded))['bits'] == bits
            if expanded:
                assert floor(text,raw,0) == bits
                assert sum(len(b)-len(b.decode(CODECS[e])) for e,m,b in plan.segments
                           if m == 4) == t
                expected = (26,30,6,22) if t == 5 else (29,4,30,22)
                assert tuple(e for e,m,b in plan.segments) == expected
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{t}-{tag}.png').write_bytes(png)
        print('t',t,'8-L to 4-L, X 1272 Y 457, both readers',raw.hex(),flush=True)


def check(rows):
    assert rows
    counts = Counter()
    for side,p,g,first,last,end,start,k,_ in rows:
        assert side == start == end == 1 and first == last == 4 and 1 <= k <= 6
        score = 3*p-g-24*min(k,5)
        assert (score,p%8) in ((436,1),(448,6))
        counts[k,score] += 1
        assert 568-120-score < 24
        for y in range(p,462,8):
            assert 4*y-120-score <= (1248 if y < 457 else 1272)
    print('Summaries by retained count and adjusted score',sorted(counts.items()),flush=True)
    print('X <= 1248 through 456, X <= 1272 through 461',flush=True)


def search():
    assert [capacity(v,'L') for v in (3,4,7,8)] == [440,640,1248,1552]
    assert 8*461 < 5*1248 and max(4*456-1256,4*461-1280) == 568
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='period_56_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        pairs(root/'table',root/'pairs')
        run(['g++','-std=c++20','-O3','-DQR_H7=6','-DQR_CAP56','-D_GLIBCXX_ASSERTIONS',
             HERE/'sweep.cpp','-o',root/'check'],check=True)
        with (root/'table').open() as source:
            result = check_output([root/'check','461','568',root/'index',root/'pairs'],
                                  stdin=source,text=True)
        check(parse(result))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    witnesses()
