"""Unrestricted coverage of every shift with 5 Ymid - 2 Xwide below 7,533.

Runs the flag-priced moving cut of native_flag.py with the 715 residuals
of native_max_saving_states.txt as the candidate set. The search has no
lead limit and keeps every transition that leaves the set. It passes
only when no long crossing matches and every short join below the
strict cutoff has two unmarked histories.
"""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import PIPE,Popen,run
from tempfile import TemporaryDirectory

from native_bias import check_joins
from native_carry import prepare,table
from native_cover import thresholds
from native_flag import SPLIT,check
from native_saving_bounds import CUTOFF
from native_saving_states import STATES,expanded

ROOT = Path(__file__).resolve().parent
RECORD = ROOT/'native_saving_cover.txt'


def covered():
    """Strict cutoff read from the recorded full run. Rerun verify() to check it."""
    lines = RECORD.read_text(encoding='ascii').splitlines()
    assert lines[0]=='Strict cutoff 7533 scaled thresholds 2837160 3852144'
    assert lines[1]=='Candidate residuals 715'
    assert lines[2].startswith('Forward 2837160 labels ') and lines[5].startswith('Reverse 3852144 labels ')
    assert lines[6].startswith('Short comparisons ') and lines[6].endswith(' threshold 6689304')
    assert lines[7].startswith('Cheaper joins covered ') and len(lines)==8
    return 7533


def verify(target=CUTOFF,left=639,log=None):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    states = expanded()
    assert len(states)==715
    data = prepare(list(table()))
    check(data,SPLIT)
    check_joins(data,False)
    right,flags = thresholds(target,left,False)
    flags += ['-DFLAG_PRICE','-DINDEX_CUT','-DCUT_PROGRESS','-DCOMPACT_CUT']
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'flag'
        run(['g++','-O3','-std=c++17',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        with Popen([exe,str(left),str(right),SPLIT,'joins',STATES],stdin=PIPE,stdout=PIPE,text=True) as job:
            result,_ = job.communicate(data)
            # A marked join aborts and a long match fails an assertion.
            assert job.returncode==0
    assert result.startswith('Candidate residuals 715\n')
    lines = result.splitlines()
    assert lines[-1].startswith('Cheaper joins covered ') and lines[-2].startswith('Short comparisons ')
    print(result,end='')
    print('All shifts with 5 Y - 2 X below',target,'stay inside the',len(states),'residuals at any lead')
    if log:
        head = f'Strict cutoff {target} scaled thresholds {4440*left} {888*target-4440*left}\n'
        Path(log).write_text(head+result,encoding='ascii')
    return result


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--target',type=int,default=CUTOFF,help='Strict score cutoff')
    parser.add_argument('--left',type=int,default=639)
    parser.add_argument('--log',type=Path)
    verify(**vars(parser.parse_args()))
