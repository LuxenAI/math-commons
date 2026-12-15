"""A sharp count-sensitive staircase for 7-M to 3-M. See PERIOD_M.md."""
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs
from frontier_m import ROWS
from larger import TMP, tables
from mappings import CODECS
from optimize import capacity, certify
from period_q import parse
from projection import floor

OUT = Path(__file__).resolve().parent/'out'/'period-m'
# Expanded price, t, strict price, original point, UTF-8 prefix.
CASES = ((342,1,896,342,''),
         (342,2,872,326,'߿'),
         (350,1,928,350,''),
         (350,2,904,334,'߿'),
         (350,3,880,326,'☃'))


def upper(y,t):
    return 920 + 32*((y-342)//8) - 24*t


def example(y,t):
    [(point,prefix)] = [(p,a) for v,k,x,p,a in CASES if (v,k) == (y,t)]
    [(s,h)] = [(s,h) for v,x,s,h in ROWS if v == point]
    return prefix+s, prefix.encode()+bytes.fromhex(h)


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    for y,t,x,_,_ in CASES:
        text,raw = example(y,t)
        assert upper(y,t) == x
        for expanded,version,bits in ((False,7,x),(True,3,y)):
            v,plan,png = certify(text,raw,'M',expanded)
            assert (v,plan.bits) == (version,bits)
            assert next(proofs(text,raw,expanded))['bits'] == bits
            if expanded:
                assert floor(text,raw,0) == y
                assert sum(len(b)-len(b.decode(CODECS[a])) for a,m,b in plan.segments if m == 4) == t
            suffix = 'expanded' if expanded else 'strict'
            (OUT/f'{y}-{t}-{suffix}.png').write_bytes(png)
        print('Y',y,'t',t,'X',x,'both readers',raw.hex(),flush=True)


def check(rows):
    counts = Counter()
    minima = {}
    for direction,p,g,first,last,end,start,k,_ in rows:
        assert direction == start == end == 1 and first == last == 4
        assert 1 <= k <= 4 and 182 <= p <= 352
        counts[k] += 1
        f = 3*p - g - 24*k
        minima[k] = min(minima.get(k,f),f)
        if k == 4:
            assert p%8 == 1 and f >= 436
        else:
            assert f >= 448 + 4*((p-342)%8)
        for y in range(p,353):
            # Both ends are Byte. Without another header, omitted
            # prices are divisible by eight. A header costs >=48 score.
            penalty = 48*int((y-p)%8 != 0)
            if k == 4:
                assert 4*y-f-24*k-penalty < 872
            else:
                assert 4*y-f-penalty <= upper(y,0)
    assert counts == {1:61,2:35,3:11,4:2}
    print('Summaries by retained count',sorted(counts.items()),flush=True)
    print('Least normalized scores',sorted(minima.items()),flush=True)
    assert upper(341,1) == 864 and upper(352,4) == 856
    for y in range(342,353):
        predicted = {t:upper(y,t) for t in range(1,4) if upper(y,t) > 864}
        actual = {t:x for v,t,x,_,_ in CASES if v <= y}
        assert predicted == actual and max(actual.values()) <= capacity(7,'M')
    print('Sharp upper prices at caps 342 through 349 and 350 through 352',flush=True)


def verify():
    assert [capacity(v,'M') for v in (2,3,6,7)] == [224,352,864,992]
    assert 8*352 < 5*864
    count = 352//8
    budget = 4*352-872
    assert (count,budget) == (44,536)
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='period_m_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        run(['g++','-O3','-std=c++20',f'-DQR_H7={count}',
             'sweep.cpp','-o',root/'check'],check=True)
        with (root/'table').open() as source:
            result = check_output([root/'check','352',str(budget),root/'index'],
                                  stdin=source,text=True)
        check(parse(result))
    witnesses()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
