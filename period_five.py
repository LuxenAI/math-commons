"""Sharp 535-bit score at t=5 and all equality prices. See PERIOD_FIVE.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs, words
from larger import TMP, tables
from mappings import CODECS
from optimize import capacity, certify, solve
from period_q import parse
from projection import floor

HERE = Path(__file__).resolve().parent
OUT = HERE/'out'/'period-five'
PRICES = tuple(range(577,698,8))
MIDDLE = 10

# A UTF-8 start, variable assignment 4, one shared dot, assignment 22.
A = '鬯ЏŴŹ'
B = ('Ć´ĆšĘ´ĘšŹŽŹšŽźŽąźĽźąĽĽĽąĄĽĄąˇĽ',
     'Ć´ĆđĆŽĘđĘźŹđŹĽŹšŽĽŽąźĽźąĽĽĽąĄĽĄąˇĽ',
     'Ć´ĆđĆŽĆšĆźĘđĘźŹđŹĽŹšŽĽŽąźĽźąĽĽĽąĄĽĄąˇĽ',
     'Ć´ĆđĆŽĆšĆźĆđĘźĘđŹźŹđŽźŽšŽĽŽąźĽźąĽĽĽąĄĽĄąˇĽ')
C = ('ЅА€ЅР€НЈЭЈнЈэЈ§ЈВ\xa0', 'ЅА€ЅР€НЈЭЈнЈэЈ§ЈВВ\xa0',
     'ЅА¤НА€НР€ЭЈнЈэЈ§ЈВВ\xa0', 'ЅА¤НА€НР€ЭЈнЈэЈ§ЈВВ\xa0№')


def example(y):
    i,j = divmod(PRICES.index(y),4)
    b,c = B[i]+'§',C[j]
    raw = A.encode()+b.encode(CODECS[4])+bytes.fromhex('a1a4')+c.encode(CODECS[22])
    return A+b+'·'+c,raw


def check(rows):
    prices = [577+32*i+8*j for i in range(4) for j in range(3)]
    expected = [(1,p,3*p-532,4,4,1,1,5,1) for p in prices]
    assert sorted(rows) == expected
    assert max(prices) < 801
    assert sorted(set(prices) | {p+8 for p in prices}) == list(PRICES)
    # The first raw strict word can be Kanji. Its scalar is unique
    # from the indicated UTF-8 word on the expanded side.
    y = bytes.fromhex('e9acaf')
    x = bytes.fromhex('e9ac')
    c = y.decode()
    assert c == A[0] and (26,4) in words(c,True,0)[y]
    assert (20,8) in words(c,False,0)[x]
    assert 12+12+8*len(y) == 48
    assert 8*len(x)-13 == 3 and 532+3 == 535
    assert 3*357 > 2*535
    print('Retained prices',*prices,flush=True)
    print('All first pairs isolated Kanji. Sharp score 535 at',len(PRICES),'prices',flush=True)


def search():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='period_five_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        run(['g++','-std=c++20','-O3','-DQR_H7=5','-DQR_FIVE','-D_GLIBCXX_ASSERTIONS',
             HERE/'sweep.cpp','-o',root/'check'],check=True)
        with (root/'table').open() as source:
            result = check_output([root/'check','fold','534',root/'index'],
                                  stdin=source,text=True)
        check(parse(result))


def first_version(prices,level):
    return next(v for v in range(1,27) if prices[int(v>=MIDDLE)] <= capacity(v,level))


def witnesses():
    OUT.mkdir(exist_ok=True,parents=True)
    for y in PRICES:
        text,raw = example(y)
        x,z = 4*y-535,5*y-686
        assert y == 8*len(text)+145 and len(raw) == len(text)+6
        assert solve(text,raw,0,False).bits == x
        assert solve(text,raw,1,False).bits == z
        cert = proofs(text,raw,False)
        assert (next(cert)['bits'],next(cert)['bits']) == (x,z)
        assert next(proofs(text,raw,True))['bits'] == floor(text,raw,0) == y
        versions = []
        for level in 'LMQH':
            old = first_version((x,z),level)
            new = first_version((y,y),level)
            assert new < MIDDLE
            for expanded,expected in ((False,old),(True,new)):
                v,plan,png = certify(text,raw,level,expanded)
                assert v == expected
                if expanded:
                    assert plan.bits == y
                    assert [(e,m) for e,m,b in plan.segments] == [(26,4),(4,4),(30,13),(22,4)]
                    assert sum(len(b)-len(b.decode(CODECS[e]))
                               for e,m,b in plan.segments if m == 4) == 5
                else:
                    assert plan.bits == (x if v < MIDDLE else z)
                    assert plan.segments[0] == (20,8,bytes.fromhex('e9ac'))
                tag = 'expanded' if expanded else 'strict'
                (OUT/f'{y}-{level}-{tag}.png').write_bytes(png)
            versions.append(f'{level} {old}->{new}')
        print('Y',y,'X',x,'middle',z,'both readers',*versions,flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    search()
    witnesses()
