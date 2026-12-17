"""Extract residuals required by a length improvement at completed lead three."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_windows import payload

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'native_length_states.txt'
CUTOFF = 2444


def extract(log,limit):
    header,lines = log.split('States\n')
    print(header,end='')
    states = list(map(int,lines.split()))
    assert states==sorted(set(states)) and states[0]==0 and 177 in states
    assert header.startswith('potential 101 33117\n')
    assert ' minimum 1967\n' in header
    if limit==2074:
        assert len(states)==891
    else:
        assert limit==CUTOFF
        assert header.startswith('potential 101 33117\nPrefix including exits 27783583\nSuffix 33987684\n')
        assert DATA.read_bytes()==lines.encode('ascii')
    print('Lead-three B cutoff',limit,'states',len(states),sha256(lines.encode()).hexdigest())
    return states


def verify(pilot=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    limit = 2074 if pilot else CUTOFF
    with TemporaryDirectory() as folder:
        exe = Path(folder)/'cut'
        run(['g++','-std=c++17','-O3','-DLENGTH_CUT',ROOT/'native_cut.cpp','-o',exe],check=True)
        data = payload()
        log = check_output([exe,str(limit)],input=data,text=True)
    extract(log,limit)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    verify(**vars(parser.parse_args()))
