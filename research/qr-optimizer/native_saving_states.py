"""Recover all residuals on D < 7533 shifts at lead at most three."""
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_cover import candidate
from native_windows import payload

ROOT = Path(__file__).resolve().parent
STATES = ROOT/'native_max_saving_states.txt'


def expanded():
    raw = STATES.read_text(encoding='ascii')
    rows = list(map(int,raw.split()))
    assert rows==sorted(set(rows)) and len(rows)==715
    assert all(0<=v>>48<369 for v in rows)
    assert candidate()<=set(rows)
    return set(rows)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'recover'
        run(['g++','-std=c++17','-O3',ROOT/'native_cut.cpp','-o',exe],check=True)
        result = check_output([exe,'saving'],text=True,input=payload())
    log,states = result.split('States\n')
    assert states==STATES.read_text(encoding='ascii')
    print(log,end='')
    print('D below 7533 at lead through three, recovered',len(expanded()),'residuals')


if __name__=='__main__':
    verify()
