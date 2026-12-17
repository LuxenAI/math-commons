"""Sharp Y prices by aligned version at completed lead at most three."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from native_limit import table
from native_residue import thresholds, transitions
from native_windows import payload

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-cut'
RENDER = {
    (40,'L',False):(26,22507,10475),
    (38,'M',False):(25,15941,7839),
    (33,'Q',False):(24,8921,5031),
    (33,'H',False):(25,6761,4167),
    (37,'H',False):(27,8441,4997),
}
CUTOFFS = {1:7490,2:42430}


def exact(exe,data,band):
    return check_output([exe,str(band)],text=True,input=data)


def check():
    data = payload()
    queues = set()
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'extract'
        run(['g++','-O3','-std=c++17',ROOT/'native_cut.cpp','-o',exe],check=True)
        for band,cutoff in CUTOFFS.items():
            print('Band',band,'strict cutoff',cutoff,flush=True)
            log,states = exact(exe,data,band).split('States\n')
            print(log,end='',flush=True)
            values = set(map(int,states.split()))
            assert len(values)=={1:629,2:459}[band]
            queues.update(values)
    from native_cover import candidate
    assert len(queues)==629 and queues==candidate()
    raw = transitions(list(table()),states=queues)
    assert sum(map(len,raw.values()))==1379
    thresholds(raw,RENDER,OUT,(1398,3310),CUTOFFS)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
