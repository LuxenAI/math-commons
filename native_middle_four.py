"""Verify the version 1–27 sharp prices for a completed lead of up to four."""
from csv import DictReader
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_cut_four import covered
from native_middle import FLOOR, OUT
from native_windows import payload
from optimize import capacity

ROOT = Path(__file__).resolve().parent
LIMIT = 63663


def budgets():
    with (OUT/'prices.csv').open(encoding='ascii') as file:
        cases = list(DictReader(file))
    assert len(cases)==108
    keys = {(s['level'],int(s['aligned'])) for s in cases}
    assert keys=={(e,v) for v in range(1,28) for e in 'LMQH'}
    z = max(capacity(9,e) for e in 'LMQH')
    assert z==1856 and 25*z+129*(z//25)<FLOOR<LIMIT
    comparisons = []
    for case in cases:
        e = case['level']
        v,u,y = (int(case[k]) for k in ('aligned','best','Y'))
        assert 1<=u<=v and y<=capacity(u,e)
        if v<10:
            assert u==v
            continue
        assert 10<=u<=26
        x = capacity(v-1,e)+1
        comparisons.append((43*(y-1)-18*x,v,e))
    assert len(comparisons)==72 and max(comparisons)==(LIMIT-1,13,'L')
    print('108 prices, narrow score at most',25*z+129*(z//25),
          'maximum middle budget',max(comparisons)[0],flush=True)


def check():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    budgets()
    data = payload(4)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'middle-four'
        run(['g++','-O3','-std=c++17','-DMIDDLE_FOUR',
             ROOT/'native_cut_four.cpp','-o',exe],check=True)
        print('Both prices at middle widths, strict cutoff',LIMIT,flush=True)
        result = check_output([exe],text=True,input=data)
    covered(result,'middle')


if __name__=='__main__':
    check()
